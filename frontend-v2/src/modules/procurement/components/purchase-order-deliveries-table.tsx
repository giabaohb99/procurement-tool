import { Plus, Trash2 } from 'lucide-react'
import { useMemo } from 'react'

import type { Supplier } from '@/modules/production/types/supplier'
import { DATE_CONTROL_MIN_WIDTH } from '@/shared/data-table/line-column-width'
import { LinesTable } from '@/shared/data-table/lines-table'
import type { SortValue } from '@/shared/utils/compare-sort-values'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { NumberInput, PRICE_MAX_DECIMALS } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/shared/ui/select'
import {
  DELIVERY_SOURCE,
  DELIVERY_SOURCE_CODE,
  labelOf,
  PO_DELIVERY_STATUS,
} from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import { getStatusRank } from '@/shared/utils/status-rank'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { purchasableWarehouses } from '../api/purchase-request-support-api'
import { usePurchaseRequestWarehouses } from '../hooks/use-purchase-request-support'
import { PurchaseOrderDeliveryCard } from './purchase-order-delivery-card'
import { PurchaseOrderDeliveryFiles } from './purchase-order-delivery-files'
import { PurchaseOrderDeliveryStockCell } from './purchase-order-delivery-stock-cell'
import type {
  PurchaseOrderDelivery,
  PurchaseOrderDeliveryStockSync,
  PurchaseOrderItem,
} from '../types/purchase-order-detail'
import {
  describeDeleteBlocker,
  describeWarehouseMismatch,
  isShipUnitLocked,
} from '../utils/purchase-order-delivery-base'

/** Đơn vị tính của cước vận chuyển — cố định theo nghiệp vụ, không lấy từ danh mục ĐVT. */
const SHIP_UNITS = ['Kiện', 'Chuyến', 'm2', 'tấn'] as const

/** Giá trị giả cho lựa chọn "NCC tự vận chuyển" (không có mã trong danh mục). */
const SELF_CARRIER = '__self__'

/**
 * Đổi khóa khi thêm/sắp lại cột hoặc khi đổi bộ cột hiện mặc định: bố cục cũ trong
 * localStorage giữ nguyên thứ tự đã lưu và ĐẨY cột mới xuống cuối bảng, còn danh
 * sách cột ẩn thì bám luôn theo lần mở đầu tiên — người dùng cũ sẽ vẫn thấy bảng
 * rút gọn dù mã nguồn đã bỏ chế độ đó.
 */
const TABLE_STORAGE_KEY = 'purchase-order-deliveries-v4'

/** NCC tự vận chuyển đã có sẵn lựa chọn riêng — lọc bản ghi trùng tên trong danh mục. */
const SELF_CARRIER_NAME = 'ncc tự vận chuyển'

interface PurchaseOrderDeliveriesTableProps {
  item: PurchaseOrderItem
  /** Đơn đã duyệt + có quyền ghi thì mới nhập được tiến độ giao. */
  editable: boolean
  /** Đơn vị vận chuyển (`supplier_type = 'transport'`). */
  carriers: Supplier[]
  /** Cho gắn/xóa tệp của lần giao — mở cả khi đơn đã hoàn thành. */
  attachEditable: boolean
  purchaseOrderId: number
  /** Tệp chọn trước khi lần giao được lưu, khóa theo chỉ số lần giao. */
  pendingFiles: Record<number, File[]>
  onChange: (deliveries: PurchaseOrderDelivery[]) => void
  onPendingFilesChange: (deliveryIndex: number, files: File[]) => void
  /** Xóa lần giao làm lệch chỉ số các lần sau — trang phải dời giỏ tệp theo. */
  onDeliveryRemoved?: (deliveryIndex: number) => void
  /** Nút "Thêm lần giao" nằm trên thanh công cụ của bảng. */
  onAdd?: () => void
  /** bao-CR-810: đối chiếu với sổ kho theo id lần giao (`stock_sync` của chi tiết ĐMH). */
  stockSync?: Record<string, PurchaseOrderDeliveryStockSync>
}

/**
 * Bảng các LẦN GIAO của một dòng hàng: nhận hàng nhiều đợt, mỗi đợt có số hóa
 * đơn, cước vận chuyển và công nợ riêng.
 *
 * Dùng chung khung `LinesTable` với bảng dòng hàng YCMH/YCBG/ĐMH: ẩn/hiện, ghim,
 * kéo giãn, đổi thứ tự cột. Bảng mở sẵn ĐỦ 27 CỘT: mở chế độ rút gọn thì mất
 * đúng những cột người nhập hàng cần (số hóa đơn, công nợ, cước vận chuyển, các
 * mốc trễ hạn), mà không ai biết là đang bị giấu bớt.
 *
 * Các cột ngày lệch (Ngày QĐ, Trễ CK/QĐ) và công nợ (Đã trả / Còn lại) do
 * BACKEND tính — hiện chỉ đọc, sửa tay ở đây sẽ lệch với sổ công nợ.
 */
export function PurchaseOrderDeliveriesTable({
  item,
  editable,
  carriers,
  attachEditable,
  purchaseOrderId,
  pendingFiles,
  onChange,
  onPendingFilesChange,
  onDeliveryRemoved,
  onAdd,
  stockSync,
}: PurchaseOrderDeliveriesTableProps) {
  const { data: warehouses } = usePurchaseRequestWarehouses()
  const deliveries = item.deliveries ?? []
  //  Khổ điện thoại: 27 cột thành thẻ, mỗi ô một hàng có nhãn (`PurchaseOrderDeliveryCard`).
  const asCards = useIsMobile()

  //  Danh mục NCC có sẵn một nhà "NCC tự vận chuyển"; giữ lại thì ô chọn hiện hai
  //  dòng chữ y hệt nhau mà chỉ một dòng lưu đúng ý nghĩa "NCC tự giao".
  const selectableCarriers = useMemo(
    () =>
      carriers.filter((carrier) => (carrier.name || '').trim().toLowerCase() !== SELF_CARRIER_NAME),
    [carriers],
  )

  const columns = useMemo<LinesTableColumn[]>(() => [
    {
      key: 'delivery_no',
      header: 'Lần',
      width: 70,
      minWidth: 50,
      hideable: false,
      defaultPinned: true,
      align: 'center',
    },
    //  bao-CR-810: lần giao do thu mua lập hay do kho thêm lúc nhận hàng.
    { key: 'source', header: 'Nguồn', width: 110, minWidth: 70 },
    { key: 'warehouse', header: 'Kho nhận', width: 140, minWidth: 90 },
    { key: 'carrier', header: 'Đơn vị vận chuyển', width: 190, minWidth: 120 },
    { key: 'ship_qty', header: 'SL gửi', width: 100, minWidth: 60, align: 'right' },
    {
      key: 'ship_unit',
      header: 'ĐVT VC',
      width: 110,
      minWidth: 70,
      compactHidden: true,
    },
    //  Ba cột dội lại từ DÒNG HÀNG (không phải của lần giao) để đối chiếu ngay tại
    //  chỗ nhập: đặt bao nhiêu, giá nào, thuế mấy phần trăm.
    { key: 'qty_order', header: 'SL đặt', width: 100, minWidth: 60, align: 'right' },
    { key: 'received_qty', header: 'SL nhận', width: 110, minWidth: 60, align: 'right' },
    {
      key: 'price',
      header: 'Đơn giá',
      width: 130,
      minWidth: 80,
      align: 'right',
      compactHidden: true,
    },
    {
      key: 'vat',
      header: 'VAT%',
      width: 80,
      minWidth: 60,
      align: 'right',
      compactHidden: true,
    },
    {
      key: 'received_amount',
      header: 'Thành tiền (nhận)',
      width: 150,
      minWidth: 90,
      align: 'right',
    },
    {
      key: 'invoice_no',
      header: 'Số hóa đơn',
      width: 150,
      minWidth: 90,
      compactHidden: true,
    },
    {
      key: 'invoice_date',
      header: 'Ngày hóa đơn',
      control: 'date',
      width: DATE_CONTROL_MIN_WIDTH,
      compactHidden: true,
    },
    {
      key: 'paid',
      header: 'Đã trả',
      width: 130,
      minWidth: 80,
      align: 'right',
      compactHidden: true,
    },
    {
      key: 'remaining',
      header: 'Còn lại',
      width: 130,
      minWidth: 80,
      align: 'right',
      compactHidden: true,
    },
    {
      key: 'promised_date',
      header: 'Cam kết giao',
      control: 'date',
      width: DATE_CONTROL_MIN_WIDTH,
    },
    { key: 'received_date', header: 'Ngày nhận', control: 'date', width: DATE_CONTROL_MIN_WIDTH },
    {
      //  Đây là SỐ NGÀY quy định và người dùng nhập được — trước gắn nhãn "Ngày
      //  QĐ" nên bị đọc nhầm là cột ngày.
      key: 'std_days',
      header: 'Số ngày QĐ',
      width: 100,
      minWidth: 70,
      align: 'right',
      compactHidden: true,
    },
    {
      key: 'regulated_date',
      header: 'Ngày QĐ',
      width: 130,
      minWidth: 100,
      align: 'center',
      compactHidden: true,
    },
    {
      key: 'diff_promise',
      header: 'Trễ CK',
      width: 110,
      minWidth: 60,
      align: 'center',
      compactHidden: true,
    },
    {
      key: 'diff_regulated',
      header: 'Trễ QĐ',
      width: 110,
      minWidth: 60,
      align: 'center',
      compactHidden: true,
    },
    {
      //  Lệch giữa ngày quy định và NGÀY KINH DOANH YÊU CẦU CÓ HÀNG của dòng —
      //  khác `diff_regulated` (lệch với ngày nhận thật).
      key: 'diff_required',
      header: 'Trễ QĐ-KD',
      width: 110,
      minWidth: 70,
      align: 'center',
      compactHidden: true,
    },
    { key: 'status', header: 'Trạng thái giao', width: 130, minWidth: 90, align: 'center' },
    //  bao-CR-810 (tài liệu Kho 03 mục 5.3): số lần nhận, ĐMH / sổ kho / chờ ghi, phiếu kho trỏ lần giao.
    { key: 'stock', header: 'Sổ kho', width: 220, minWidth: 140 },
    {
      key: 'shipping_unit_price',
      header: 'Đơn giá VC',
      width: 140,
      minWidth: 80,
      align: 'right',
      compactHidden: true,
    },
    {
      key: 'shipping_amount',
      header: 'Thành tiền VC',
      width: 140,
      minWidth: 80,
      align: 'right',
      compactHidden: true,
    },
    {
      key: 'extra_request',
      header: 'Yêu cầu khác',
      width: 170,
      minWidth: 110,
      compactHidden: true,
    },
    { key: 'files', header: 'Phiếu giao', width: 180, minWidth: 120 },
    {
      key: 'action',
      header: 'Thao tác',
      width: 80,
      minWidth: 60,
      hideable: false,
      align: 'center',
    },
  ], [])

  const patch = (index: number, changes: Partial<PurchaseOrderDelivery>) =>
    onChange(
      deliveries.map((delivery, current) =>
        current === index ? { ...delivery, ...changes } : delivery,
      ),
    )

  function pickCarrier(index: number, value: string) {
    if (value === SELF_CARRIER) {
      patch(index, { carrier_code: '', carrier_name: 'NCC tự vận chuyển' })
      return
    }
    const carrier = carriers.find((option) => option.code === value)
    patch(index, { carrier_code: value, carrier_name: carrier?.name ?? '' })
  }

  //  Nhãn nguồn theo bộ mã `DELIVERY_SOURCE`; lần giao chưa lưu máy chủ sẽ gắn nguồn thu mua — hiện sẵn cho khỏi ô trống.
  const sourceLabel = (delivery: PurchaseOrderDelivery) =>
    delivery.created_source_label ||
    labelOf(DELIVERY_SOURCE, String(delivery.created_source ?? DELIVERY_SOURCE_CODE.PURCHASING))

  const syncOf = (delivery: PurchaseOrderDelivery) =>
    delivery.id ? stockSync?.[String(delivery.id)] : undefined

  function remove(index: number) {
    onChange(deliveries.filter((_, current) => current !== index))
    onDeliveryRemoved?.(index)
  }

  /** Thành tiền nhận = SL nhận x đơn giá x (1 + VAT) của dòng hàng — ô và cột xếp dùng chung. */
  const receivedAmount = (delivery: PurchaseOrderDelivery) =>
    (delivery.received_qty || 0) * (item.price || 0) * (1 + (item.vat || 0) / 100)

  /**
   * Giá trị để XẾP từng cột khi bấm tiêu đề (duoc-CR-744) — đúng thứ ô đang hiện. Ba cột
   * dội lại từ dòng hàng (SL đặt, Đơn giá, VAT) đọc từ `item`; cột công nợ và các mốc trễ
   * trả `null` ở đúng chỗ ô để trống (lần giao chưa lưu, chưa nhận hàng, chưa có ngày yêu
   * cầu) để dòng đó xuống cuối. "Phiếu giao" và "Thao tác" trả `undefined` -> không bấm được.
   */
  function getSortValue(key: string, delivery: PurchaseOrderDelivery): SortValue {
    switch (key) {
      case 'delivery_no':
        return delivery.delivery_no
      case 'source':
        return sourceLabel(delivery)
      case 'stock':
        return syncOf(delivery)?.stock_qty ?? null
      case 'warehouse':
        return delivery.warehouse_code
      case 'carrier':
        return delivery.carrier_name
      case 'ship_qty':
        return delivery.ship_qty
      case 'ship_unit':
        return delivery.ship_unit
      //  SL đặt / Đơn giá / VAT dội từ DÒNG HÀNG nên mọi lần giao cùng một số: bật xếp thì bấm
      //  tiêu đề không đổi gì, đúng kiểu "bấm không ăn" mà duoc-CR-744 đang dọn. Trả `undefined`.
      case 'qty_order':
      case 'price':
      case 'vat':
        return undefined
      case 'received_qty':
        return delivery.received_qty
      case 'received_amount':
        return receivedAmount(delivery)
      case 'invoice_no':
        return delivery.invoice_no
      case 'invoice_date':
        return delivery.invoice_date
      case 'paid':
        return delivery.id ? (delivery.paid ?? 0) : null
      case 'remaining':
        return delivery.id ? (delivery.remaining ?? 0) : null
      case 'promised_date':
        return delivery.promised_date
      case 'received_date':
        return delivery.received_date
      case 'std_days':
        return delivery.std_days
      case 'regulated_date':
        return delivery.regulated_date ?? null
      case 'diff_promise':
        return delivery.received_date ? (delivery.diff_promise ?? null) : null
      case 'diff_regulated':
        return delivery.received_date ? (delivery.diff_regulated ?? null) : null
      case 'diff_required':
        return item.required_date ? (delivery.diff_required ?? null) : null
      case 'status':
        return getStatusRank(PO_DELIVERY_STATUS, delivery.status)
      case 'shipping_unit_price':
        return delivery.shipping_unit_price
      case 'shipping_amount':
        return delivery.shipping_amount
      case 'extra_request':
        return delivery.extra_request
      default:
        return undefined
    }
  }

  function renderCell(key: string, delivery: PurchaseOrderDelivery, index: number) {
    switch (key) {
      case 'delivery_no':
        return (
          <NumberCell
            value={delivery.delivery_no}
            editable={editable}
            onChange={(value) => patch(index, { delivery_no: value })}
          />
        )

      case 'source':
        return sourceLabel(delivery)

      case 'stock':
        return <PurchaseOrderDeliveryStockCell sync={syncOf(delivery)} />

      case 'warehouse': {
        const mismatch = describeWarehouseMismatch(delivery.warehouse_code, syncOf(delivery))
        const field = editable ? (
          <SearchSelect
            searchInTrigger
            wrap
            value={delivery.warehouse_code || ''}
            placeholder="Chọn kho"
            searchPlaceholder="Tìm theo mã hoặc tên kho…"
            options={purchasableWarehouses(warehouses?.items).map((warehouse) => ({
              value: warehouse.code,
              label: `${warehouse.code} — ${warehouse.name}`,
            }))}
            onChange={(value) => {
              //  Chọn lại đúng mục đang chọn thì thôi — Radix Select cũ không bắn sự kiện.
              if (value === (delivery.warehouse_code || '')) return
              patch(index, { warehouse_code: value })
            }}
          />
        ) : (
          delivery.warehouse_code || ''
        )
        if (!mismatch) return field
        return (
          <div className="space-y-1">
            {field}
            <p role="alert" className="text-xs whitespace-normal text-warning">
              {mismatch}
            </p>
          </div>
        )
      }

      case 'carrier':
        return editable ? (
          <SearchSelect
            searchInTrigger
            wrap
            value={delivery.carrier_code || (delivery.carrier_name ? SELF_CARRIER : '')}
            placeholder="Chọn đơn vị VC"
            searchPlaceholder="Gõ để tìm đơn vị VC…"
            options={[
              { value: SELF_CARRIER, label: 'NCC tự vận chuyển' },
              ...selectableCarriers.map((carrier) => ({
                value: carrier.code,
                label: carrier.name,
              })),
            ]}
            onChange={(value) => {
              //  Chọn lại đúng mục đang chọn thì thôi — Radix Select cũ không bắn sự kiện.
              if (value === (delivery.carrier_code || (delivery.carrier_name ? SELF_CARRIER : '')))
                return
              pickCarrier(index, value)
            }}
          />
        ) : (
          delivery.carrier_name || ''
        )

      case 'ship_qty':
        return (
          <NumberCell
            value={delivery.ship_qty}
            editable={editable}
            onChange={(value) => patch(index, { ship_qty: value })}
          />
        )

      case 'ship_unit':
        //  bao-CR-810: lần giao đã có số nhận thì máy chủ từ chối đổi đơn vị giao (số nhận, phiếu kho tính theo nó).
        if (editable && isShipUnitLocked(delivery))
          return (
            <span title="Lần giao đã nhận hàng, không đổi được đơn vị giao. Hủy các lần nhận hoặc thêm lần giao mới">
              {delivery.ship_unit || item.unit || ''}
            </span>
          )
        return editable ? (
          <Select
            value={delivery.ship_unit || undefined}
            onValueChange={(value) => patch(index, { ship_unit: value })}
          >
            <SelectTrigger className="w-full">
              <SelectValue placeholder="Chọn ĐVT" />
            </SelectTrigger>
            <SelectContent>
              {SHIP_UNITS.map((unit) => (
                <SelectItem key={unit} value={unit}>
                  {unit}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        ) : (
          delivery.ship_unit || ''
        )

      //  Ba ô sau lấy thẳng từ dòng hàng, chỉ để đọc — sửa phải sửa ở dòng hàng.
      case 'qty_order':
        return <span className="tabular-nums">{formatQuantity(item.qty_order || 0)}</span>

      case 'price':
        return <span className="tabular-nums">{formatUnitPrice(item.price || 0)}</span>

      case 'vat':
        return <span className="tabular-nums">{Number(item.vat) || 0}%</span>

      case 'received_qty':
        return (
          <NumberCell
            value={delivery.received_qty}
            editable={editable}
            onChange={(value) => patch(index, { received_qty: value })}
          />
        )

      case 'received_amount':
        return (
          <span className="font-semibold tabular-nums">
            {formatMoney(receivedAmount(delivery))} đ
          </span>
        )

      case 'invoice_no':
        return editable ? (
          <Input
            value={delivery.invoice_no || ''}
            placeholder="Số HĐ đợt này"
            // bao-CR-367 (port v2): KHÔNG tự điền ngày hôm nay khi gõ số hóa đơn.
            // Ngày hóa đơn là ngày trên tờ hóa đơn của NCC, không phải ngày nhập;
            // tự điền là ngày sai chảy tiếp sang YCTT (delivery_invoice_date).
            onChange={(event) => patch(index, { invoice_no: event.target.value })}
          />
        ) : (
          delivery.invoice_no || ''
        )

      case 'invoice_date':
        return (
          <DateCell
            value={delivery.invoice_date}
            editable={editable}
            onChange={(value) => patch(index, { invoice_date: value })}
          />
        )

      case 'paid':
        return (
          <span className="font-medium tabular-nums text-success">
            {delivery.id ? `${formatMoney(delivery.paid ?? 0)} đ` : ''}
          </span>
        )

      case 'remaining':
        return (
          <span
            className={cn(
              'font-medium tabular-nums',
              (delivery.remaining ?? 0) > 0 ? 'text-destructive' : 'text-muted-foreground',
            )}
          >
            {delivery.id ? `${formatMoney(delivery.remaining ?? 0)} đ` : ''}
          </span>
        )

      case 'promised_date':
        return (
          <DateCell
            value={delivery.promised_date}
            editable={editable}
            onChange={(value) => patch(index, { promised_date: value })}
          />
        )

      case 'received_date':
        return (
          <DateCell
            value={delivery.received_date}
            editable={editable}
            onChange={(value) => patch(index, { received_date: value })}
          />
        )

      case 'std_days':
        return (
          <NumberCell
            value={delivery.std_days}
            editable={editable}
            onChange={(value) => patch(index, { std_days: value })}
          />
        )

      case 'regulated_date':
        return (
          <span className="whitespace-nowrap text-muted-foreground">
            {formatDate(delivery.regulated_date ?? '') || ''}
          </span>
        )

      case 'diff_promise':
        return <LateCell value={delivery.received_date ? delivery.diff_promise : undefined} />

      case 'diff_regulated':
        return <LateCell value={delivery.received_date ? delivery.diff_regulated : undefined} />

      //  Mốc so ở đây là ngày kinh doanh YÊU CẦU có hàng của dòng, không phải
      //  ngày nhận — chưa có ngày yêu cầu thì không có gì để so.
      case 'diff_required':
        return <LateCell value={item.required_date ? delivery.diff_required : undefined} />

      //  `status` là MÃ (B-06) chứ không phải nhãn tiếng Việt — so với chuỗi
      //  "Đã nhận" thì luôn trượt, badge hiện chữ 'received' và tô sai màu.
      case 'status':
        return delivery.status ? (
          <Badge
            variant="secondary"
            className={cn(
              'border-0',
              delivery.status === 'received'
                ? 'bg-success/10 text-success'
                : delivery.status === 'defect'
                  ? 'bg-destructive/10 text-destructive'
                  : 'bg-warning/10 text-warning',
            )}
          >
            {labelOf(PO_DELIVERY_STATUS, delivery.status) || delivery.status}
          </Badge>
        ) : (
          ''
        )

      case 'shipping_unit_price':
        return (
          <NumberCell
            value={delivery.shipping_unit_price}
            editable={editable}
            maxDecimals={PRICE_MAX_DECIMALS}
            format={formatUnitPrice}
            // Cước = đơn giá × SL gửi; vẫn cho sửa tay ô thành tiền bên cạnh.
            onChange={(value) =>
              patch(index, {
                shipping_unit_price: value,
                shipping_amount: value * (delivery.ship_qty || 0),
              })
            }
          />
        )

      case 'shipping_amount':
        return (
          <NumberCell
            value={delivery.shipping_amount}
            editable={editable}
            format={formatMoney}
            onChange={(value) => patch(index, { shipping_amount: value })}
          />
        )

      case 'extra_request':
        return editable ? (
          <Input
            value={delivery.extra_request || ''}
            onChange={(event) => patch(index, { extra_request: event.target.value })}
          />
        ) : (
          delivery.extra_request || ''
        )

      case 'files':
        return (
          <PurchaseOrderDeliveryFiles
            deliveryId={delivery.id}
            purchaseOrderId={purchaseOrderId}
            editable={attachEditable}
            pendingFiles={pendingFiles[index] ?? []}
            onPendingFilesChange={(files) => onPendingFilesChange(index, files)}
          />
        )

      case 'action': {
        if (!editable) return null
        const blocker = describeDeleteBlocker(syncOf(delivery))
        if (blocker)
          return (
            <span className="text-xs whitespace-normal text-muted-foreground" title={blocker}>
              Có phiếu kho
            </span>
          )
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            className="text-destructive hover:text-destructive"
            title="Xóa lần giao"
            onClick={() => remove(index)}
          >
            <Trash2 />
          </Button>
        )
      }

      default:
        return null
    }
  }

  const addButton = onAdd && (
    <Button type="button" variant="outline" size="sm" onClick={onAdd}>
      <Plus />
      Thêm lần giao
    </Button>
  )

  if (asCards) {
    //  Ô ở thẻ đi đúng thứ tự cột của bảng; bỏ cột Thao tác (nút xóa đã nằm trên
    //  đầu thẻ) và Trạng thái giao (huy hiệu đã đứng cạnh "Lần n" ở đầu thẻ).
    const fields = columns
      .filter((column) => column.key !== 'action' && column.key !== 'status')
      .map((column) => ({ key: column.key, label: column.header }))
    return (
      <div className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm font-medium">Giao hàng nhiều lần ({deliveries.length} lần)</span>
          {addButton}
        </div>
        <div className="overflow-hidden rounded-lg border">
          {deliveries.length === 0 ? (
            <p className="px-4 py-8 text-center text-sm text-muted-foreground">
              Chưa có lần giao nào.
            </p>
          ) : (
            <div className="divide-y">
              {deliveries.map((delivery, index) => (
                <PurchaseOrderDeliveryCard
                  key={delivery.id ?? `new-${index}`}
                  delivery={delivery}
                  index={index}
                  fields={fields}
                  renderField={(key) => renderCell(key, delivery, index)}
                  receivedAmount={renderCell('received_amount', delivery, index)}
                  status={renderCell('status', delivery, index)}
                  onRemove={
                    editable && !describeDeleteBlocker(syncOf(delivery))
                      ? () => remove(index)
                      : undefined
                  }
                  defaultOpen={editable && !delivery.id}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    )
  }

  return (
    <LinesTable
      columns={columns}
      rows={deliveries}
      storageKey={TABLE_STORAGE_KEY}
      rowKey={(delivery, index) => delivery.id ?? `new-${index}`}
      renderCell={renderCell}
      getSortValue={getSortValue}
      title={`Giao hàng nhiều lần (${deliveries.length} lần)`}
      emptyMessage="Chưa có lần giao nào."
      cellClassName={(key) =>
        key === 'files' || key === 'stock' ? 'whitespace-normal' : undefined
      }
      actions={addButton}
    />
  )
}

/**
 * Ô số của một lần giao. Dùng `NumberInput` (ngăn nghìn kiểu Việt) chứ không dùng
 * `<Input type="number">`: cột này toàn tiền và số lượng, để số trần `3500000` thì
 * đọc lướt qua nhầm bậc ngay.
 */
function NumberCell({
  value,
  editable,
  onChange,
  maxDecimals,
  format = formatQuantity,
}: {
  value: number
  editable: boolean
  onChange: (value: number) => void
  maxDecimals?: number
  format?: (value: number) => string
}) {
  if (!editable) return <span className="tabular-nums">{format(value || 0)}</span>

  return (
    <NumberInput
      className="px-2 text-right"
      value={value ?? 0}
      maxDecimals={maxDecimals}
      onChange={onChange}
    />
  )
}

function DateCell({
  value,
  editable,
  onChange,
}: {
  value: string
  editable: boolean
  onChange: (value: string) => void
}) {
  if (!editable) return <span>{formatDate(value) || ''}</span>

  return <DatePicker size="sm" value={value || ''} placeholder="" onChange={onChange} />
}

/** Số ngày trễ: âm = trễ hạn nên tô đỏ, còn lại để trung tính. */
function LateCell({ value }: { value?: number }) {
  if (value === undefined || value === null)
    return null
  return (
    <span className={cn('tabular-nums', value < 0 && 'font-semibold text-destructive')}>
      {value}
    </span>
  )
}
