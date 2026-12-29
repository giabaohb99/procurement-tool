import { Copy, Pencil, X } from 'lucide-react'
import type { ReactNode } from 'react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { NumberInput } from '@/shared/ui/number-input'
import { cn } from '@/shared/utils/cn'
import { formatQty } from '../utils/format-qty'
import {
  orderLineHints,
  type OrderHintContext,
  type OrderLineDraft,
  type OrderLineErrors,
  type OrderLineField,
} from '../utils/order-line-draft'
import { RequestProductName } from './request-product-name'
import { RequestProductSelect } from './request-product-select'

//  Bề rộng đủ để mười cột nằm gọn ở khổ 1440 như bản mẫu 1.1 (M6).
const COLUMNS: LinesTableColumn[] = [
  { key: 'line_no', header: 'No.', width: 44, align: 'center' },
  { key: 'request_code', header: 'Từ yêu cầu', width: 100 },
  { key: 'product_code', header: 'Mã hàng *', width: 130, minWidth: 120, hideable: false },
  { key: 'product_name', header: 'Tên sản phẩm', width: 160, wrap: true },
  { key: 'unit_name', header: 'ĐVT', width: 56, compactHidden: true },
  { key: 'wish_processor_name', header: 'NCC Kinh doanh đề xuất', width: 140, wrap: true, compactHidden: true },
  { key: 'qty_available', header: 'Còn chờ lên đơn', width: 110, align: 'right' },
  { key: 'qty_ordered', header: 'SL đặt *', width: 120, minWidth: 120, hideable: false },
  { key: 'qty_sample', header: 'SL mẫu Lab', width: 90 },
  { key: 'actions', header: 'Thao tác', width: 84, align: 'center', hideable: false },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

/** Trang chi tiết có thêm nút mở popup dòng ở cột Thao tác. */
const COLUMNS_WITH_OPEN = COLUMNS.map((column) => (column.key === 'actions' ? { ...column, width: 116 } : column))

interface OrderFormLinesTableProps {
  lines: OrderLineDraft[]
  /** Đơn không từ yêu cầu: ô mã hàng chọn tự do. */
  free: boolean
  hintContext: Omit<OrderHintContext, 'lines'>
  /** Lỗi theo thứ tự dòng; chỉ có sau khi bấm Lưu. */
  errors: Record<number, OrderLineErrors>
  onChangeLine: (index: number, line: OrderLineDraft) => void
  onRemoveLine: (index: number) => void
  /** Nhân bản dòng: dòng mới nằm ngay dưới dòng gốc. */
  onDuplicateLine: (index: number) => void
  /** Mở popup dòng (chi tiết và nhập kho) của dòng đã lưu; trang tạo không truyền. */
  onOpenLine?: (lineId: number) => void
  actions?: ReactNode
}

/** Bảng dòng gõ được của Đơn hàng sản xuất: trang tạo (M6) và trang chi tiết khi đơn còn nháp hoặc bị trả lại. */
export function OrderFormLinesTable({
  lines,
  free,
  hintContext,
  errors,
  onChangeLine,
  onRemoveLine,
  onDuplicateLine,
  onOpenLine,
  actions,
}: OrderFormLinesTableProps) {
  const ctx: OrderHintContext = { ...hintContext, lines }

  const renderCell = (key: string, line: OrderLineDraft, index: number): ReactNode => {
    const position = index + 1
    const lineErrors = errors[index] ?? {}
    const withError = (field: OrderLineField, control: ReactNode, below?: ReactNode) => (
      <div className="space-y-1">
        {control}
        {lineErrors[field] && (
          <p data-line-error className="text-xs whitespace-normal text-destructive">
            {lineErrors[field]}
          </p>
        )}
        {below}
      </div>
    )

    switch (key) {
      case 'line_no':
        return position
      case 'request_code':
        return line.request_code || <span className="text-muted-foreground">không</span>
      case 'product_code':
        //  Dòng không từ yêu cầu (kể cả dòng vừa nhân bản ở đơn từ yêu cầu) chọn mã được.
        if (line.request_line_id != null) {
          return withError('product_id', <span className="font-semibold">{line.product_code}</span>)
        }
        return withError(
          'product_id',
          <RequestProductSelect
            productId={line.product_id}
            productCode={line.product_code}
            ariaLabel={`Mã hàng dòng ${position}`}
            invalid={Boolean(lineErrors.product_id)}
            onPick={(product) =>
              onChangeLine(index, {
                ...line,
                product_id: product.id,
                product_code: product.code,
                product_name: product.name,
                legal_name: product.legal_name,
                unit_name: product.unit_name,
              })
            }
          />,
        )
      case 'product_name':
        return <RequestProductName name={line.product_name} legalName={line.legal_name} />
      case 'unit_name':
        return line.unit_name
      case 'wish_processor_name':
        return line.wish_processor_name
      case 'qty_available':
        return line.qty_available == null ? (
          <span>—</span>
        ) : (
          <span className="tabular-nums">{formatQty(Math.max(0, line.qty_available))}</span>
        )
      case 'qty_ordered': {
        const hints = orderLineHints(line, ctx)
        return withError(
          'qty_ordered',
          <NumberInput
            aria-label={`Số đặt dòng ${position}`}
            value={line.qty_ordered}
            className={cn('h-8', lineErrors.qty_ordered && 'border-destructive')}
            onChange={(value) => onChangeLine(index, { ...line, qty_ordered: value, copied_qty: false })}
          />,
          hints.map((hint) => (
            <p key={hint} data-line-hint className="text-xs whitespace-normal text-amber-700 dark:text-amber-400">
              {hint}
            </p>
          )),
        )
      }
      case 'qty_sample':
        return withError(
          'qty_sample',
          <NumberInput
            aria-label={`Số mẫu Lab dòng ${position}`}
            value={line.qty_sample}
            className={cn('h-8', lineErrors.qty_sample && 'border-destructive')}
            onChange={(value) => onChangeLine(index, { ...line, qty_sample: value })}
          />,
        )
      case 'actions': {
        const locked = line.receipt_count > 0
        //  Dòng chưa lưu, hay vừa đổi mã hàng mà chưa lưu, thì máy chủ chưa có đúng dòng đó để ghi lần nhập.
        const openTitle =
          line.id === null
            ? 'Lưu đơn rồi mới mở được chi tiết dòng'
            : line.product_changed
              ? 'Dòng vừa đổi mã hàng, lưu đơn rồi mới mở được chi tiết'
              : `Chi tiết & nhập kho (${line.receipt_count} lần)`
        return (
          <div className="flex items-center justify-center">
            {onOpenLine && (
              <span title={openTitle}>
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  className="size-8"
                  disabled={line.id === null || line.product_changed}
                  aria-label={`${openTitle} dòng ${position}`}
                  onClick={() => line.id !== null && onOpenLine(line.id)}
                >
                  <Pencil className="size-4" />
                </Button>
              </span>
            )}
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="size-8"
              title="Nhân bản dòng"
              aria-label={`Nhân bản dòng ${position}`}
              onClick={() => onDuplicateLine(index)}
            >
              <Copy className="size-4" />
            </Button>
            {lines.length > 1 && (
              <Button
                type="button"
                variant="ghost"
                size="icon"
                className="size-8 text-destructive"
                disabled={locked}
                title={locked ? 'Dòng đã có lần nhập, không bỏ được' : 'Bỏ dòng'}
                aria-label={`Bỏ dòng ${position}`}
                onClick={() => onRemoveLine(index)}
              >
                <X className="size-4" />
              </Button>
            )}
          </div>
        )
      }
      default:
        return null
    }
  }

  return (
    <div className="space-y-2">
      <LinesTable
        columns={onOpenLine ? COLUMNS_WITH_OPEN : COLUMNS}
        rows={lines}
        storageKey="production-order-form-lines"
        rowKey={(line) => line.key}
        renderCell={renderCell}
        title={`Danh sách sản phẩm (${lines.length} dòng)`}
        actions={actions}
        emptyMessage="Chưa có sản phẩm nào."
      />
      <p className="text-xs text-muted-foreground">
        {free
          ? 'Đơn không từ yêu cầu: chọn mã hàng tự do, thêm được nhiều dòng.'
          : 'Đặt ít hơn số còn chờ thì phần còn lại vẫn nằm ở thẻ Chờ lên đơn. Đặt nhiều hơn thì máy nhắc, không chặn.'}
      </p>
    </div>
  )
}
