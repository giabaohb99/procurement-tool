import { Eye, Pencil } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatUnitPrice } from '@/shared/utils/format-money'
import { LineDateInput } from '../additions/line-dates'
import type { OrderDatesPatch, OrderDetailLine, ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { packText } from '../utils/order-line-draft'
import { LinePriceInput } from './line-price-input'
import { ReceivedProgress } from './received-progress'

//  Cột theo plan điều 68 (bản mẫu 2.6, vOrd): số riêng từng cột, chỉ Đã nhận về kèm thanh.
const BASE_COLUMNS: LinesTableColumn[] = [
  { key: 'product', header: 'Sản phẩm', width: 150, minWidth: 140, wrap: true, hideable: false },
  { key: 'qty_ordered', header: 'Số đặt', width: 120, align: 'right' },
  { key: 'need_date', header: 'Yêu cầu sẵn kho', width: 118 },
  { key: 'qty_produced', header: 'Đã SX', width: 68, align: 'right' },
  { key: 'qty_invoiced', header: 'Có hóa đơn', width: 102, align: 'right' },
  { key: 'qty_received', header: 'Đã nhận về', width: 112 },
  { key: 'qty_remaining', header: 'Còn lại chưa SX', width: 116, align: 'right' },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

const DATE_COLUMNS: LinesTableColumn[] = [
  { key: 'line_ready', header: 'NCC đủ NVL', width: 140, control: 'date' },
  { key: 'line_expected', header: 'Dự kiến có hàng', width: 150, control: 'date' },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

const PRICE_COLUMNS: LinesTableColumn[] = [
  { key: 'unit_price', header: 'Đơn giá gia công', width: 136, align: 'right' },
  { key: 'subtotal', header: 'Tạm tính', width: 92, align: 'right' },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

const ACTION_COLUMN: LinesTableColumn = {
  key: 'actions',
  header: 'Chi tiết',
  width: 66,
  align: 'center',
  hideable: false,
  sortable: false,
}

const PRODUCE_LABEL: Record<OrderDetailLine['produce_label'], { text: string; className: string }> = {
  under: { text: 'Chưa SX hết', className: 'text-muted-foreground' },
  exact: { text: 'SX đủ', className: 'text-emerald-700 dark:text-emerald-400' },
  over: { text: 'SX vượt', className: 'text-amber-700 dark:text-amber-400' },
}

/** Số còn lại kèm nhãn. Làm vượt thì còn lại là 0, không hiện số âm (điều 61, L13); nhãn SX vượt đã nói phần vượt. */
export function RemainingQty({ line }: { line: OrderDetailLine }) {
  const label = Number(line.qty_produced) > 0 ? PRODUCE_LABEL[line.produce_label] : null
  return (
    <div className="tabular-nums">
      {formatQty(Math.max(0, Number(line.qty_remaining)))}
      {label && <p className={cn('text-xs', label.className)}>{label.text}</p>}
    </div>
  )
}

interface OrderLinesTableProps {
  orderId: number
  /** Có thì thêm hai cột ngày theo từng sản phẩm. */
  order?: ProductionOrderDetail
  onPatchDates?: (patch: OrderDatesPatch) => Promise<unknown>
  lines: OrderDetailLine[]
  onOpenLine: (line: OrderDetailLine) => void
  /** Popup dòng còn ô sửa được (số đặt, lần nhập): nút là cây viết. Chỉ xem thì là hình con mắt (plan điều 60). */
  canEditLine?: boolean
  /** Có quyền xem đơn giá gia công: thêm hai cột Đơn giá, Tạm tính (plan điều 64). */
  showPrice?: boolean
  canEditPrice?: boolean
}

/** Bảng *Sản phẩm* của đơn đã gửi duyệt: số để đọc nhanh; sửa số đặt và ghi lần nhập ở popup dòng. */
export function OrderLinesTable({ orderId, order, onPatchDates, lines, onOpenLine, canEditLine = false, showPrice = false, canEditPrice = false }: OrderLinesTableProps) {
  const columns = [
    ...BASE_COLUMNS.slice(0, 3),
    ...(order ? DATE_COLUMNS : []),
    ...(showPrice ? PRICE_COLUMNS : []),
    ...BASE_COLUMNS.slice(3),
    ACTION_COLUMN,
  ]

  const renderCell = (key: string, line: OrderDetailLine) => {
    switch (key) {
      case 'product':
        return (
          <>
            <b>{line.product_code}</b>
            <p className="text-xs text-muted-foreground">{[line.product_name, line.request_code].filter(Boolean).join(' · ')}</p>
          </>
        )
      case 'qty_ordered':
        return (
          <div className="tabular-nums">
            <b>
              {formatQty(line.qty_ordered)} {line.unit_name.toLowerCase()}
            </b>
            <p className="text-xs text-muted-foreground">
              {packText(Number(line.qty_ordered), line.pack_size)}
              {Number(line.qty_sample) > 0 && `, mẫu ${formatQty(line.qty_sample)}`}
            </p>
          </div>
        )
      case 'need_date':
        if (line.need_date) return formatDate(line.need_date)
        //  Dòng từ yêu cầu mà máy chủ chưa trả ngày thì để trống, không nói là không có.
        return line.request_line_id == null ? <span className="text-muted-foreground">Không có</span> : null
      case 'line_ready':
      case 'line_expected':
        return order && <LineDateInput order={order} lineId={line.id} field={key === 'line_ready' ? 'ready' : 'expected'} needDate={line.need_date} label={`${key === 'line_ready' ? 'NCC đủ NVL' : 'Dự kiến có hàng'} ${line.product_code}`} onPatchDates={onPatchDates} />
      case 'unit_price': {
        const price = line.unit_price ?? null
        if (canEditPrice) {
          return <LinePriceInput orderId={orderId} lineId={line.id} label={`Đơn giá gia công ${line.product_code}`} price={price} />
        }
        return price == null ? <span className="text-muted-foreground">Chưa có</span> : formatUnitPrice(price)
      }
      case 'subtotal':
        return line.unit_price == null ? null : formatMoney(Number(line.unit_price) * Number(line.qty_ordered))
      case 'qty_produced':
      case 'qty_invoiced':
        return <span className="tabular-nums">{formatQty(line[key])}</span>
      case 'qty_received':
        return <ReceivedProgress received={line.qty_received} total={line.qty_ordered} />
      case 'qty_remaining':
        return <RemainingQty line={line} />
      case 'actions': {
        const title = 'Thông tin sản phẩm'
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            className="size-8"
            title={title}
            aria-label={`${title} dòng ${line.line_no}`}
            onClick={() => onOpenLine(line)}
          >
            {canEditLine ? <Pencil className="size-4" /> : <Eye className="size-4" />}
          </Button>
        )
      }
      default:
        return null
    }
  }

  return (
    <LinesTable
      columns={columns}
      rows={lines}
      storageKey="production-order-detail-lines-v3"
      rowKey={(line) => line.id}
      renderCell={renderCell}
      title={`Danh sách sản phẩm (${lines.length} dòng)`}
      emptyMessage="Đơn chưa có dòng nào."
    />
  )
}
