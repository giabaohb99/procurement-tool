import { useMemo } from 'react'
import { Trash2 } from 'lucide-react'

import { useAuthStore } from '@/core/auth/auth-store'
import { useWarehouseOptions } from '@/modules/inventory/hooks/use-inventory-catalog'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { NumberInput, PRICE_MAX_DECIMALS } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatPercent, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import type { SalesOrderLine, SalesOrderLineBatch, SalesOrderPickOptions } from '../types/sales-order'
import { addDays, daysBetween, describeBatchStatus } from '../utils/sales-order-rules'
import { CrmStatusPill } from './crm-status-pill'
import { SalesOrderBatchFiles } from './sales-order-batch-files'

/** Giá trị ô Đơn vị vận chuyển khi NCC tự chở. */
const SELF_CARRIER = '__self__'
const SELF_CARRIER_NAME = 'NCC tự vận chuyển'

interface SalesOrderLineBatchesTableProps {
  batches: SalesOrderLineBatch[]
  line: Pick<SalesOrderLine, 'qty' | 'unit_price' | 'vat_pct' | 'unit'>
  /** Ngày yêu cầu của đơn — mốc tính Ngày QĐ. */
  orderDate: string | null | undefined
  /** Ngày sẵn kho NCC kinh doanh yêu cầu — mốc tính Trễ QĐ-KD. */
  salesDueDate: string | null | undefined
  /** Phía sản xuất ghi được (sửa ô ngay trên bảng). */
  editable: boolean
  /** Người xem thấy phần nhận hàng của sản xuất (kho, vận chuyển, chi phí, hóa đơn, phiếu giao). */
  productionDetail: boolean
  carriers?: SalesOrderPickOptions['carriers']
  onChange: (batches: SalesOrderLineBatch[]) => void
}

/** Cột kinh doanh thấy: tiến độ và mốc giao, không có vận chuyển / chi phí / hóa đơn. */
const SALES_COLUMNS = new Set([
  'no', 'ready_date', 'ready_qty', 'received_qty', 'received_date', 'committed_date', 'late_sales', 'status', 'note', 'recorded',
])

/**
 * Bảng **Các lần sản xuất và nhận hàng** của một dòng đơn hàng — khuôn bảng *Giao hàng (nhiều lần)* trong Chi tiết dòng của Đơn
 * mua hàng (11/12/2026): lần, ngày + SL sẵn kho NCC, kho nhận, đơn vị vận chuyển, SL gửi, ĐVT VC, SL đặt, SL nhận, đơn giá, VAT,
 * thành tiền nhận, hóa đơn, cam kết giao, ngày nhận, số ngày QĐ, ngày QĐ, các mốc trễ, trạng thái giao, đơn giá + thành tiền
 * VC, chi phí khác, yêu cầu khác, phiếu giao, người / lúc ghi nhận. **Kinh doanh chỉ thấy nhóm cột tiến độ**; chuyên viên điều
 * phối (`production_order.read`) thấy đủ, có `production_order.write` thì sửa ngay trên bảng.
 */
export function SalesOrderLineBatchesTable({
  batches,
  line,
  orderDate,
  salesDueDate,
  editable,
  productionDetail,
  carriers,
  onChange,
}: SalesOrderLineBatchesTableProps) {
  const userId = useAuthStore((s) => s.user?.id ?? 0)
  const { data: warehouses } = useWarehouseOptions()
  const whOptions = (warehouses?.items ?? []).map((w) => ({ value: w.code, label: w.code, hint: w.name }))
  const carrierOptions = [
    { value: SELF_CARRIER, label: SELF_CARRIER_NAME, hint: '' },
    ...(carriers ?? []).map((c) => ({ value: c.code, label: c.code, hint: c.name })),
  ]

  const columns = useMemo<LinesTableColumn[]>(() => {
    const all: LinesTableColumn[] = [
      { key: 'no', header: 'Lần', width: 56, align: 'center', hideable: false, defaultPinned: true, sortable: false },
      { key: 'ready_date', header: 'Ngày sẵn kho NCC', width: 150 },
      { key: 'ready_qty', header: 'SL sẵn kho', width: 110, align: 'right' },
      { key: 'warehouse_code', header: 'Kho nhận', width: 150 },
      { key: 'carrier', header: 'Đơn vị vận chuyển', width: 180 },
      { key: 'ship_qty', header: 'SL gửi', width: 90, align: 'right' },
      { key: 'ship_unit', header: 'ĐVT VC', width: 90 },
      { key: 'order_qty', header: 'SL đặt', width: 90, align: 'right', compactHidden: true },
      { key: 'received_qty', header: 'SL nhận', width: 110, align: 'right' },
      { key: 'unit_price', header: 'Đơn giá', width: 110, align: 'right', compactHidden: true },
      { key: 'vat_pct', header: 'VAT%', width: 70, align: 'center', compactHidden: true },
      { key: 'received_amount', header: 'Thành tiền (nhận)', width: 140, align: 'right' },
      { key: 'invoice_no', header: 'Số hóa đơn', width: 130 },
      { key: 'invoice_date', header: 'Ngày hóa đơn', width: 150 },
      { key: 'committed_date', header: 'Cam kết giao', width: 150 },
      { key: 'received_date', header: 'Ngày nhận', width: 150 },
      { key: 'std_days', header: 'Số ngày QĐ', width: 90, align: 'right' },
      { key: 'regulated_date', header: 'Ngày QĐ', width: 110 },
      { key: 'late_committed', header: 'Trễ CK', width: 80, align: 'center' },
      { key: 'late_regulated', header: 'Trễ QĐ', width: 80, align: 'center' },
      { key: 'late_sales', header: 'Trễ QĐ-KD', width: 90, align: 'center' },
      { key: 'status', header: 'Trạng thái giao', width: 130, align: 'center' },
      { key: 'shipping_unit_price', header: 'Đơn giá VC', width: 120, align: 'right' },
      { key: 'shipping_amount', header: 'Thành tiền VC', width: 130, align: 'right' },
      { key: 'other_cost', header: 'Chi phí khác', width: 120, align: 'right' },
      { key: 'note', header: 'Yêu cầu khác', width: 170 },
      { key: 'files', header: 'Phiếu giao', width: 170, sortable: false },
      { key: 'recorded', header: 'Ghi nhận', width: 170 },
      ...(editable ? [{ key: 'remove', header: '', width: 50, sortable: false, hideable: false }] : []),
    ]
    return productionDetail ? all : all.filter((c) => SALES_COLUMNS.has(c.key))
  }, [editable, productionDetail])

  const patch = (index: number, value: Partial<SalesOrderLineBatch>) =>
    onChange(batches.map((b, i) => (i === index ? { ...b, ...value } : b)))
  const afterVat = Number(line.unit_price || 0) * (1 + Number(line.vat_pct || 0) / 100)
  const regulated = (b: SalesOrderLineBatch) => addDays(orderDate, Number(b.std_days) || 0)
  const late = (from: string | null | undefined, b: SalesOrderLineBatch) => {
    const d = daysBetween(from, b.received_date)
    if (d === null) return null
    return <span className={cn('tabular-nums', d > 0 ? 'font-semibold text-destructive' : 'text-muted-foreground')}>{d}</span>
  }
  const date = (index: number, key: 'ready_date' | 'received_date' | 'committed_date' | 'invoice_date', b: SalesOrderLineBatch) =>
    editable ? (
      <DatePicker size="sm" value={b[key] ?? ''} clearable onChange={(v) => patch(index, { [key]: v || null })} />
    ) : (
      formatDate(b[key])
    )
  const num = (
    index: number,
    key: 'ready_qty' | 'received_qty' | 'ship_qty' | 'shipping_unit_price' | 'shipping_amount' | 'other_cost' | 'std_days',
    b: SalesOrderLineBatch,
    price = false,
  ) =>
    editable ? (
      <NumberInput
        aria-label={`${key} lần ${index + 1}`}
        className="text-right"
        maxDecimals={price ? PRICE_MAX_DECIMALS : undefined}
        value={Number(b[key] ?? 0)}
        onChange={(v) => patch(index, { [key]: v })}
      />
    ) : key === 'shipping_unit_price' ? (
      formatUnitPrice(Number(b[key] ?? 0))
    ) : key === 'shipping_amount' || key === 'other_cost' ? (
      formatMoney(Number(b[key] ?? 0))
    ) : (
      formatQuantity(Number(b[key] ?? 0))
    )
  const text = (index: number, key: 'ship_unit' | 'invoice_no' | 'note', b: SalesOrderLineBatch, max: number) =>
    editable ? (
      <Input aria-label={`${key} lần ${index + 1}`} maxLength={max} value={b[key] ?? ''} onChange={(e) => patch(index, { [key]: e.target.value })} />
    ) : (
      (b[key] ?? '')
    )

  const renderCell = (key: string, b: SalesOrderLineBatch, index: number) => {
    switch (key) {
      case 'no':
        return index + 1
      case 'ready_date':
      case 'received_date':
      case 'committed_date':
      case 'invoice_date':
        return date(index, key, b)
      case 'ready_qty':
      case 'received_qty':
      case 'ship_qty':
      case 'std_days':
        return num(index, key, b)
      case 'shipping_unit_price':
        return num(index, key, b, true)
      case 'shipping_amount':
      case 'other_cost':
        return num(index, key, b)
      case 'ship_unit':
        return text(index, key, b, 25)
      case 'invoice_no':
        return text(index, key, b, 50)
      case 'note':
        return text(index, key, b, 255)
      case 'warehouse_code':
        return editable ? (
          <SearchSelect
            size="sm"
            clearable
            ariaLabel={`Kho nhận lần ${index + 1}`}
            value={b.warehouse_code ?? ''}
            options={whOptions}
            placeholder="Chọn kho…"
            onChange={(v) => patch(index, { warehouse_code: v })}
          />
        ) : (
          b.warehouse_code
        )
      case 'carrier':
        return editable ? (
          <SearchSelect
            size="sm"
            clearable
            ariaLabel={`Đơn vị vận chuyển lần ${index + 1}`}
            value={b.carrier_code ? b.carrier_code : b.carrier_name ? SELF_CARRIER : ''}
            options={carrierOptions}
            placeholder="Chọn đơn vị VC…"
            onChange={(v) =>
              patch(
                index,
                !v
                  ? { carrier_code: '', carrier_name: '' }
                  : v === SELF_CARRIER
                    ? { carrier_code: '', carrier_name: SELF_CARRIER_NAME }
                    : { carrier_code: v, carrier_name: carriers?.find((c) => c.code === v)?.name ?? v },
              )
            }
          />
        ) : (
          b.carrier_name
        )
      case 'order_qty':
        return <span className="text-muted-foreground">{formatQuantity(line.qty)}</span>
      case 'unit_price':
        return <span className="text-muted-foreground">{formatUnitPrice(line.unit_price)}</span>
      case 'vat_pct':
        return <span className="text-muted-foreground">{formatPercent(line.vat_pct)}</span>
      case 'received_amount':
        return <span className="font-semibold tabular-nums">{formatMoney(Number(b.received_qty || 0) * afterVat) || '0'}</span>
      case 'regulated_date':
        return <span className="text-muted-foreground">{formatDate(regulated(b))}</span>
      case 'late_committed':
        return late(b.committed_date, b)
      case 'late_regulated':
        return late(regulated(b), b)
      case 'late_sales':
        return late(salesDueDate, b)
      case 'status': {
        const s = describeBatchStatus(b)
        return <CrmStatusPill tone={s.tone} label={s.label} />
      }
      case 'files':
        return <SalesOrderBatchFiles batchId={b.id} editable={editable} />
      case 'recorded':
        return b.updated_at ? (
          <span className="text-xs text-muted-foreground">
            {formatDate(b.updated_at)} {b.updated_at.slice(11, 16)}
            {b.updated_by_name ? ` · ${b.updated_by_name}` : ''}
          </span>
        ) : (
          <span className="text-xs text-muted-foreground">Chưa lưu</span>
        )
      case 'remove':
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            aria-label={`Xóa lần ${index + 1}`}
            onClick={() => onChange(batches.filter((_, i) => i !== index))}
          >
            <Trash2 className="text-destructive" />
          </Button>
        )
      default:
        return null
    }
  }

  return (
    <LinesTable
      columns={columns}
      rows={batches}
      storageKey={`customer.sales-order-line-batches.${productionDetail ? 'production' : 'sales'}.${userId}`}
      rowKey={(b, index) => b.id ?? `new-${index}`}
      renderCell={renderCell}
      defaultCompact
      cellClassName={(key) => (key === 'received_amount' ? 'bg-warning/8' : undefined)}
      getSortValue={(key, b, index) =>
        key === 'no'
          ? index
          : key === 'received_amount'
            ? Number(b.received_qty || 0) * afterVat
            : key === 'status'
              ? describeBatchStatus(b).label
              : key === 'carrier'
                ? (b.carrier_name ?? '')
                : key === 'regulated_date'
                  ? regulated(b)
                  : key === 'late_committed'
                    ? daysBetween(b.committed_date, b.received_date)
                    : key === 'late_regulated'
                      ? daysBetween(regulated(b), b.received_date)
                      : key === 'late_sales'
                        ? daysBetween(salesDueDate, b.received_date)
                        : key === 'recorded'
                          ? (b.updated_at ?? null)
                          : ((b as Record<string, unknown>)[key] as string | number | null | undefined)
      }
      title={`Danh sách các lần (${batches.length} lần)`}
      emptyMessage={editable ? 'Chưa có lần nào — bấm Thêm lần.' : 'Chưa có lần sản xuất nào.'}
    />
  )
}
