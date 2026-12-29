import { Eye, Pencil } from 'lucide-react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import type { OrderDetailLine } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { ReceivedProgress } from './received-progress'
import { RequestProductName } from './request-product-name'

//  Bề rộng đủ để 13 cột nằm gọn ở khổ 1440 như bản mẫu 1.1; bảng chỉ xem nên không có nút sắp (đỡ chỗ tiêu đề).
const BASE_COLUMNS: LinesTableColumn[] = [
  { key: 'line_no', header: '#', width: 36, align: 'center' },
  { key: 'product_code', header: 'Mã hàng', width: 100, hideable: false },
  { key: 'product_name', header: 'Tên hàng', width: 140, wrap: true },
  { key: 'category_name', header: 'Phân loại', width: 80, wrap: true, compactHidden: true },
  { key: 'unit_name', header: 'ĐVT', width: 50, compactHidden: true },
  { key: 'qty_ordered', header: 'SL đặt', width: 76, align: 'right' },
  { key: 'qty_sample', header: 'Mẫu Lab', width: 70, align: 'right', compactHidden: true },
  { key: 'qty_sent', header: 'Gửi NCC', width: 76, align: 'right' },
  { key: 'qty_produced', header: 'Đã SX', width: 70, align: 'right' },
  { key: 'qty_invoiced', header: 'Có hóa đơn', width: 84, align: 'right', compactHidden: true },
  { key: 'qty_received', header: 'Tiến độ nhận', width: 104 },
  { key: 'qty_remaining', header: 'Còn lại chưa SX', width: 108, align: 'right' },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

const ACTION_COLUMN: LinesTableColumn = {
  key: 'actions',
  header: 'Hành động',
  width: 60,
  align: 'center',
  hideable: false,
  sortable: false,
}

const PRODUCE_LABEL: Record<OrderDetailLine['produce_label'], { text: string; className: string }> = {
  under: { text: 'Chưa SX hết', className: 'text-muted-foreground' },
  exact: { text: 'SX đủ', className: 'text-emerald-700 dark:text-emerald-400' },
  over: { text: 'SX vượt', className: 'text-amber-700 dark:text-amber-400' },
}

const NUMBER_KEYS = new Set(['qty_ordered', 'qty_sample', 'qty_sent', 'qty_produced', 'qty_invoiced'])

interface OrderLinesTableProps {
  lines: OrderDetailLine[]
  /** Mở popup dòng (M8); chưa truyền thì bảng không có cột Hành động. */
  onOpenLine?: (line: OrderDetailLine) => void
  /** Popup dòng còn ô sửa được (số đặt, lần nhập): nút là cây viết. Chỉ xem thì là hình con mắt (plan điều 60). */
  canEditLine?: boolean
}

/** Thẻ 2 *Sản phẩm* của chi tiết đơn (M7): chỉ xem. Không có cột bảy bộ phận (thiết kế màn hình M7). */
export function OrderLinesTable({ lines, onOpenLine, canEditLine = false }: OrderLinesTableProps) {
  const columns = onOpenLine ? [...BASE_COLUMNS, ACTION_COLUMN] : BASE_COLUMNS

  const renderCell = (key: string, line: OrderDetailLine) => {
    if (NUMBER_KEYS.has(key)) {
      return <span className="tabular-nums">{formatQty(line[key as keyof OrderDetailLine] as string)}</span>
    }
    switch (key) {
      case 'line_no':
        return line.line_no
      case 'product_code':
        return <span className="font-semibold">{line.product_code}</span>
      case 'product_name':
        return <RequestProductName name={line.product_name} legalName={line.legal_name} />
      case 'category_name':
        return line.category_name
      case 'unit_name':
        return line.unit_name
      case 'qty_received':
        return <ReceivedProgress received={line.qty_received} total={line.qty_ordered} />
      case 'qty_remaining': {
        const label = PRODUCE_LABEL[line.produce_label]
        return (
          <div className="tabular-nums">
            {formatQty(line.qty_remaining)}
            {label && <p className={cn('text-xs', label.className)}>{label.text}</p>}
          </div>
        )
      }
      case 'actions': {
        const title = `Chi tiết & nhập kho (${line.receipt_count} lần)`
        return (
          <Button
            type="button"
            variant="ghost"
            size="icon"
            className="size-8"
            title={title}
            aria-label={`${title} dòng ${line.line_no}`}
            onClick={(event) => {
              event.stopPropagation()
              onOpenLine?.(line)
            }}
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
      storageKey="production-order-detail-lines"
      rowKey={(line) => line.id}
      renderCell={renderCell}
      title={`Sản phẩm (${lines.length} dòng)`}
      emptyMessage="Đơn chưa có dòng nào."
    />
  )
}
