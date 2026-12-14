import { useMemo, type ReactNode } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Copy, Pencil, Plus, Trash2 } from 'lucide-react'

import { useAuthStore } from '@/core/auth/auth-store'
import type { ProductOption } from '@/modules/inventory/api/inventory-catalog-api'
import { InventoryProductPicker } from '@/modules/inventory/components/inventory-product-picker'
import { DocumentMoneyTotals } from '@/modules/procurement/components/document-money-totals'
import { PurchaseOrderAddManyLinesButton } from '@/modules/procurement/components/purchase-order-add-many-lines-button'
import { queryKeys } from '@/shared/constants/query-keys'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { useLineSelection } from '@/shared/hooks/use-line-selection'
import { BulkDeleteButton } from '@/shared/ui/bulk-delete-button'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { NumberInput, PRICE_MAX_DECIMALS } from '@/shared/ui/number-input'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatPercent, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { salesOrderApi } from '../api/sales-order-api'
import type { SalesOrderLine, StockCheckRow } from '../types/sales-order'
import { EMPTY_ORDER_LINE, sumBatches } from '../utils/sales-order-form'
import { computeLineAmount, describeLineProgress, priceBeforeVat, sumLineMoney } from '../utils/sales-order-rules'
import { describeLineStock } from '../utils/stock-choice'
import { CrmStatusPill } from './crm-status-pill'

interface SalesOrderLinesProps {
  lines: SalesOrderLine[]
  /** Kinh doanh sửa được dòng (đơn nháp / trả lại + quyền sửa). */
  editable: boolean
  /** Đơn đã gửi yêu cầu sản xuất — cột Trạng thái hiện "Đang sản xuất" khi chưa có lần sản xuất nào. */
  sentToProduction: boolean
  onChange: (lines: SalesOrderLine[]) => void
  /** Mở popup Chi tiết dòng. */
  onOpenLine: (index: number) => void
  /** Nút thêm cạnh tiêu đề (vd Tra cứu số lượng tồn). */
  extraActions?: ReactNode
  /** Kết quả đối chiếu tồn kho từng dòng (cùng chỉ số với `lines`). */
  stockChecks?: (StockCheckRow | undefined)[]
  /** Cảnh báo tồn kho, đặt ngay trên bảng. */
  notice?: ReactNode
  currency: string
}

const rowKeyOf = (row: SalesOrderLine, index: number) => row.id ?? `new-${index}`

/**
 * Khối **Dòng hàng** của đơn — khuôn thẻ Dòng hàng của Đơn mua hàng (10/12/2026): tiêu đề thẻ có Xóa đã chọn · Thêm dòng ·
 * Thêm nhiều; bảng sửa ngay trên dòng các ô hay đổi (mã hàng, ĐVT, SL đặt, đơn giá, VAT, đơn giá sau VAT), cột Hành động có
 * Chi tiết dòng (popup đủ trường sổ KD + các lần sản xuất), Nhân bản dòng, Xóa dòng; dưới bảng là tổng giá trị đặt hàng.
 * `LinesTable` nên kéo giãn / ẩn / ghim cột được, bố cục nhớ theo từng tài khoản.
 */
export function SalesOrderLines({
  lines,
  editable,
  sentToProduction,
  onChange,
  onOpenLine,
  extraActions,
  stockChecks,
  notice,
  currency,
}: SalesOrderLinesProps) {
  const qc = useQueryClient()
  const userId = useAuthStore((s) => s.user?.id ?? 0)
  const lineSelection = useLineSelection({ rows: lines, rowKey: rowKeyOf, enabled: editable })

  const columns = useMemo<LinesTableColumn[]>(
    () => [
      { key: 'no', header: '#', width: 48, minWidth: 40, hideable: false, defaultPinned: true, align: 'center', sortable: false },
      { key: 'product_code', header: editable ? 'Mã hàng *' : 'Mã hàng', width: 215, minWidth: 100, hideable: false, defaultPinned: true },
      { key: 'product_name', header: 'Tên hàng', width: 280, minWidth: 140, wrap: true, defaultPinned: true },
      { key: 'line_code', header: 'Mã YC dòng', width: 130, compactHidden: true },
      { key: 'legal_name', header: 'Tên pháp lý', width: 170, wrap: true, compactHidden: true },
      { key: 'formula_line', header: 'Dòng công thức', width: 130, compactHidden: true },
      { key: 'btp_color', header: 'Màu BTP ruột', width: 170, wrap: true, compactHidden: true },
      { key: 'unit', header: 'ĐVT', width: 90, minWidth: 50 },
      { key: 'qty', header: editable ? 'SL đặt *' : 'SL đặt', width: 110, minWidth: 60, align: 'right' },
      { key: 'stock', header: 'Tồn kho', width: 190, align: 'center' },
      { key: 'unit_price', header: 'Đơn giá', width: 120, minWidth: 70, align: 'right' },
      { key: 'vat_pct', header: 'VAT%', width: 80, minWidth: 50, align: 'center' },
      { key: 'price_after_vat', header: 'Đơn giá (Sau VAT)', width: 140, minWidth: 90, align: 'right' },
      { key: 'amount', header: 'Thành tiền đơn hàng', width: 160, minWidth: 90, align: 'right' },
      { key: 'progress', header: 'Tiến độ nhận', width: 130, align: 'center' },
      { key: 'proposed_supplier_name', header: 'NCC đề xuất', width: 130, compactHidden: true },
      { key: 'coordinator_name', header: 'CVSX phụ trách', width: 170, compactHidden: true },
      { key: 'other_requirements', header: 'Yêu cầu khác', width: 220, wrap: true, compactHidden: true },
      { key: 'customer_materials', header: 'NVL khách mang qua', width: 180, wrap: true, compactHidden: true },
      { key: 'extra_packaging', header: 'VTBB phát sinh', width: 180, wrap: true, compactHidden: true },
      { key: 'expected_collect_date', header: 'Dự kiến thu tiền', width: 130, compactHidden: true },
      { key: 'sellout_date', header: 'Dự kiến ra hết hàng', width: 140, compactHidden: true },
      { key: 'stock_qty', header: 'SL tồn', width: 100, align: 'right', compactHidden: true },
      { key: 'status', header: 'Trạng thái', width: 150, align: 'center' },
      { key: 'actions', header: 'Hành động', width: 120, align: 'center', sortable: false, hideable: false },
    ],
    [editable],
  )

  const patch = (index: number, value: Partial<SalesOrderLine>) =>
    onChange(lines.map((ln, i) => (i === index ? { ...ln, ...value } : ln)))
  const pickProduct = async (index: number, p: ProductOption) => {
    const legal = (p.legal_name ?? '').trim()
    const base = { product_code: p.code, product_name: p.name, unit: lines[index]?.unit || p.unit, legal_name: legal, formula_line: '', stock_choice: 0, stock_use_qty: 0 }
    patch(index, base)
    if (!legal) return
    //  Dòng công thức mặc định của mã vừa chọn, kèm màu BTP — không lộ mã ruột.
    try {
      const found = await qc.fetchQuery({
        queryKey: queryKeys.crm.formulaLines(legal, p.code),
        queryFn: () => salesOrderApi.formulaLines(legal, p.code),
        staleTime: 5 * 60_000,
      })
      const hit = found.items.find((f) => f.line === found.default_line)
      if (hit) {
        onChange(
          lines.map((ln, i) =>
            i === index ? { ...ln, ...base, formula_line: hit.line, btp_color: hit.btp_color || ln.btp_color } : ln,
          ),
        )
      }
    } catch {
      //  Lỗi đã được lớp gọi API báo; người dùng vẫn chọn dòng công thức trong popup được.
    }
  }
  const duplicate = (index: number) => {
    const src = lines[index]
    const copy: SalesOrderLine = { ...src, id: undefined, line_no: undefined, line_code: '', batches: [], production_note: '', stock_choice: 0, stock_use_qty: 0 }
    onChange([...lines.slice(0, index + 1), copy, ...lines.slice(index + 1)])
    lineSelection.clear()
  }
  const remove = (index: number) => {
    onChange(lines.filter((_, i) => i !== index))
    lineSelection.clear()
  }
  const amountOf = (row: SalesOrderLine) =>
    editable ? computeLineAmount(row).amount : (row.amount ?? computeLineAmount(row).amount)
  const afterVat = (row: SalesOrderLine) => Number(row.unit_price || 0) * (1 + Number(row.vat_pct || 0) / 100)

  const renderCell = (key: string, row: SalesOrderLine, index: number) => {
    const received = sumBatches(row.batches, 'received_qty')
    switch (key) {
      case 'no':
        return index + 1
      case 'product_code':
        return editable ? (
          <InventoryProductPicker code={row.product_code} name="" onPick={(p) => void pickProduct(index, p)} />
        ) : (
          <span className="font-medium">{row.product_code}</span>
        )
      case 'product_name':
        return <span className="block break-words whitespace-normal leading-snug">{row.product_name}</span>
      case 'unit':
        return editable ? (
          <Input aria-label={`ĐVT dòng ${index + 1}`} maxLength={25} value={row.unit} onChange={(e) => patch(index, { unit: e.target.value })} />
        ) : (
          row.unit
        )
      case 'qty':
        return editable ? (
          <NumberInput aria-label={`SL đặt dòng ${index + 1}`} className="text-right" value={row.qty} onChange={(v) => patch(index, { qty: v })} />
        ) : (
          formatQuantity(row.qty)
        )
      case 'unit_price':
        return editable ? (
          <NumberInput
            aria-label={`Đơn giá dòng ${index + 1}`}
            className="text-right"
            maxDecimals={PRICE_MAX_DECIMALS}
            value={row.unit_price}
            onChange={(v) => patch(index, { unit_price: v })}
          />
        ) : (
          formatUnitPrice(row.unit_price)
        )
      case 'vat_pct':
        return editable ? (
          <NumberInput aria-label={`VAT dòng ${index + 1}`} className="text-center" max={99.99} value={row.vat_pct} onChange={(v) => patch(index, { vat_pct: v })} />
        ) : (
          formatPercent(row.vat_pct)
        )
      case 'price_after_vat':
        return editable ? (
          <NumberInput
            aria-label={`Đơn giá sau VAT dòng ${index + 1}`}
            className="text-right font-semibold"
            maxDecimals={PRICE_MAX_DECIMALS}
            value={Math.round(afterVat(row) * 100) / 100}
            onChange={(v) => patch(index, { unit_price: priceBeforeVat(v, row.vat_pct) })}
          />
        ) : (
          <span className="font-semibold">{formatUnitPrice(afterVat(row))}</span>
        )
      case 'amount':
        return <span className="font-semibold tabular-nums">{formatMoney(amountOf(row)) || '0'}</span>
      case 'stock': {
        const s = describeLineStock(row, stockChecks?.[index])
        return s ? <CrmStatusPill tone={s.tone} label={s.label} /> : null
      }
      case 'progress':
        return (
          <span className="text-xs tabular-nums text-muted-foreground">
            {formatQuantity(received) || 0}/{formatQuantity(row.qty) || 0}
          </span>
        )
      case 'expected_collect_date':
      case 'sellout_date':
        return formatDate(row[key])
      case 'stock_qty':
        return formatQuantity(row.stock_qty)
      case 'status': {
        if (!row.product_code) return null
        const p = describeLineProgress(row, sentToProduction)
        return <CrmStatusPill tone={p.tone} label={p.label} />
      }
      case 'actions':
        return (
          <span className="inline-flex gap-1">
            <Button
              type="button"
              variant="ghost"
              size="icon"
              aria-label={`Chi tiết dòng ${index + 1}`}
              title={`Chi tiết & các lần sản xuất (${row.batches?.length ?? 0} lần)`}
              onClick={() => onOpenLine(index)}
            >
              <Pencil className="text-primary" />
            </Button>
            {editable && (
              <Button type="button" variant="ghost" size="icon" aria-label={`Nhân bản dòng ${index + 1}`} title="Nhân bản dòng" onClick={() => duplicate(index)}>
                <Copy className="text-muted-foreground" />
              </Button>
            )}
            {editable && (
              <Button type="button" variant="ghost" size="icon" aria-label={`Xóa dòng ${index + 1}`} title="Xóa dòng" onClick={() => remove(index)}>
                <Trash2 className="text-destructive" />
              </Button>
            )}
          </span>
        )
      default: {
        const value = (row as Record<string, unknown>)[key]
        return typeof value === 'string' || typeof value === 'number' ? value : null
      }
    }
  }

  const money = editable
    ? sumLineMoney(lines)
    : (() => {
        const total = lines.reduce((sum, ln) => sum + (ln.amount ?? 0), 0)
        const vat = lines.reduce((sum, ln) => sum + (ln.vat_amount ?? 0), 0)
        return { subtotal: total - vat, vat, total }
      })()
  const code = (currency || 'VND').toUpperCase()

  return (
    <Card className="gap-4 py-4">
      <CardHeader className="min-h-9 flex flex-row items-center justify-between gap-3 border-b px-4 pb-3!">
        <CardTitle className="text-base text-navy dark:text-foreground">Dòng hàng</CardTitle>
        <div className="flex flex-wrap items-center justify-end gap-2">
          {lineSelection.selection && (
            <BulkDeleteButton
              size="sm"
              count={lineSelection.selectedIndexes.length}
              unitLabel="dòng"
              title="Xác nhận"
              description={`Xóa ${lineSelection.selectedIndexes.length} dòng đã chọn? Dòng bỏ khỏi đơn ngay trên màn hình, bấm Lưu mới ghi xuống.`}
              confirmLabel="Đồng ý"
              onConfirm={() => {
                const drop = new Set(lineSelection.selectedIndexes)
                onChange(lines.filter((_, i) => !drop.has(i)))
                lineSelection.clear()
              }}
            />
          )}
          {editable && (
            <Button type="button" variant="outline" size="sm" onClick={() => onChange([...lines, { ...EMPTY_ORDER_LINE }])}>
              <Plus />
              Thêm dòng
            </Button>
          )}
          {editable && (
            <PurchaseOrderAddManyLinesButton
              onAdd={(count) => onChange([...lines, ...Array.from({ length: count }, () => ({ ...EMPTY_ORDER_LINE }))])}
            />
          )}
          {extraActions}
        </div>
      </CardHeader>
      <CardContent className="space-y-4 px-4">
        {notice}
        <LinesTable
          columns={columns}
          rows={lines}
          storageKey={`customer.sales-order-lines.v3.${userId}`}
          rowKey={rowKeyOf}
          renderCell={renderCell}
          selection={lineSelection.selection}
          defaultCompact
          cellClassName={(key) => (key === 'amount' ? 'bg-warning/8' : undefined)}
          getSortValue={(key, row) =>
            key === 'amount'
              ? amountOf(row)
              : key === 'price_after_vat'
                ? afterVat(row)
                : key === 'stock'
                  ? (stockChecks?.[lines.indexOf(row)]?.available ?? null)
                  : key === 'progress'
                  ? sumBatches(row.batches, 'received_qty')
                  : key === 'status'
                    ? describeLineProgress(row, sentToProduction).label
                    : ((row as Record<string, unknown>)[key] as string | number | null | undefined)
          }
          title={`Danh sách dòng hàng (${lines.filter((ln) => ln.product_code).length} dòng)`}
          emptyMessage={editable ? 'Chưa có dòng hàng — bấm Thêm dòng.' : 'Chưa có dòng hàng nào.'}
        />
        <DocumentMoneyTotals
          subtotal={money.subtotal}
          vat={money.vat}
          total={money.total}
          subtotalLabel="Giá trị đặt hàng (trước thuế)"
          totalLabel="Tổng giá trị (sau thuế)"
          currency={code}
        />
      </CardContent>
    </Card>
  )
}
