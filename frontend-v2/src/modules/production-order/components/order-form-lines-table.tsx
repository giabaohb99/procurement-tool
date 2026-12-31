import { Copy, Pencil, Trash2 } from 'lucide-react'
import type { ReactNode } from 'react'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { Button } from '@/shared/ui/button'
import { NumberInput } from '@/shared/ui/number-input'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatUnitPrice } from '@/shared/utils/format-money'
import { formatQty } from '../utils/format-qty'
import {
  daysLeft,
  orderLineHints,
  packText,
  pickProduct,
  typeBottles,
  typeCartons,
  typePackSize,
  wishMismatch,
  type OrderHintContext,
  type OrderLineDraft,
  type OrderLineErrors,
  type OrderLineField,
} from '../utils/order-line-draft'
import { todayIso } from '../utils/parse-typed-date'
import { DateCellInput } from './date-cell-input'
import { LineBomField } from '../additions/line-bom'
import { specialSummary } from '../additions/special-items-card'
import { RequestProductSelect } from './request-product-select'

//  Bày theo plan điều 67 (bản mẫu 2.6, orderForm): ba ô số lượng, dòng phụ dưới mã là tên hàng.
const COLUMNS: LinesTableColumn[] = [
  { key: 'line_no', header: 'No.', width: 44, align: 'center' },
  { key: 'product', header: 'Sản phẩm *', width: 180, minWidth: 160, hideable: false },
  { key: 'qty_carton', header: 'Thùng *', width: 90, minWidth: 90, hideable: false },
  { key: 'pack_size', header: 'Quy cách *', width: 95, minWidth: 85, hideable: false },
  { key: 'qty_ordered', header: 'Chai, gói *', width: 110, minWidth: 110, hideable: false },
  { key: 'qty_sample', header: 'Mẫu Lab', width: 82 },
  { key: 'bom', header: 'Định mức', width: 230, minWidth: 170 },
  { key: 'need_date', header: 'Yêu cầu sẵn kho', width: 150, control: 'date' },
  { key: 'actions', header: 'Thao tác', width: 116, align: 'center', hideable: false },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)

/** Hai cột tiền, chỉ cho người có quyền đơn giá gia công (plan điều 64, 67). */
const PRICE_COLUMNS: LinesTableColumn[] = [
  { key: 'unit_price', header: 'Đơn giá gia công', width: 136 },
  { key: 'subtotal', header: 'Tạm tính', width: 105, align: 'right' },
].map((column) => ({ ...column, sortable: false }) as LinesTableColumn)
const COLUMNS_WITH_PRICE = [...COLUMNS.slice(0, -1), ...PRICE_COLUMNS, ...COLUMNS.slice(-1)]

export interface LinePriceAccess {
  show: boolean
  edit: boolean
}

interface OrderFormLinesTableProps {
  price: LinePriceAccess
  lines: OrderLineDraft[]
  hintContext: Omit<OrderHintContext, 'lines'>
  /** Lỗi theo thứ tự dòng; chỉ có sau khi bấm Lưu. */
  errors: Record<number, OrderLineErrors>
  onChangeLine: (index: number, line: OrderLineDraft) => void
  onRemoveLine: (index: number) => void
  /** Nhân bản dòng: dòng mới nằm ngay dưới dòng gốc. */
  onDuplicateLine: (index: number) => void
  /** Mở popup dòng của bản đang gõ; dòng chưa lưu vẫn mở được (plan điều 67). */
  onOpenLine: (index: number) => void
  actions?: ReactNode
}

/** Bảng dòng gõ được của Đơn hàng sản xuất: trang tạo (M6) và trang chi tiết khi đơn còn nháp hoặc bị trả lại. */
export function OrderFormLinesTable({
  lines,
  price,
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
    const numberCell = (field: OrderLineField, label: string, value: number, onChange: (value: number) => void, below?: ReactNode) =>
      withError(
        field,
        <NumberInput
          aria-label={`${label} dòng ${position}`}
          value={value}
          decimals={field !== 'pack_size'}
          className={cn('h-8', lineErrors[field] && 'border-destructive')}
          onChange={onChange}
        />,
        below,
      )

    switch (key) {
      case 'line_no':
        return position
      case 'product':
        return withError(
          'product_id',
          //  Dòng không từ yêu cầu (kể cả dòng vừa nhân bản ở đơn từ yêu cầu) chọn mã được.
          line.request_line_id != null ? (
            <span className="font-semibold">{line.product_code}</span>
          ) : (
            <RequestProductSelect
              productId={line.product_id}
              productCode={line.product_code}
              ariaLabel={`Mã hàng dòng ${position}`}
              invalid={Boolean(lineErrors.product_id)}
              onPick={(product) => onChangeLine(index, pickProduct(line, product))}
            />
          ),
          line.product_name && (
            <p className="text-xs text-muted-foreground">
              {line.product_name}
              {line.unit_name && `, ${line.unit_name.toLowerCase()}`}
            </p>
          ),
        )
      case 'qty_carton':
        return (
          <NumberInput
            aria-label={`Số thùng dòng ${position}`}
            value={line.qty_carton}
            className="h-8"
            onChange={(value) => onChangeLine(index, typeCartons(line, value))}
          />
        )
      case 'pack_size':
        return numberCell('pack_size', 'Quy cách thùng', line.pack_size, (value) => onChangeLine(index, typePackSize(line, value)))
      case 'qty_ordered': {
        const hints = orderLineHints(line, ctx)
        const loose = line.pack_size > 0 && line.qty_ordered % line.pack_size !== 0
        return numberCell(
          'qty_ordered',
          'Số đặt',
          line.qty_ordered,
          (value) => onChangeLine(index, typeBottles(line, value)),
          <>
            {loose && <p className="text-xs text-muted-foreground">{packText(line.qty_ordered, line.pack_size)}</p>}
            {hints.map((hint) => (
              <p key={hint} data-line-hint className="text-xs whitespace-normal text-amber-700 dark:text-amber-400">
                {hint}
              </p>
            ))}
          </>,
        )
      }
      case 'qty_sample':
        return numberCell('qty_sample', 'Số mẫu Lab', line.qty_sample, (value) => onChangeLine(index, { ...line, qty_sample: value }))
      case 'bom':
        return <LineBomField line={{ kind: 'order', id: line.id, key: line.key, requestLineId: line.request_line_id, productId: line.product_id }} label={`Định mức dòng ${position}`} />
      case 'need_date': {
        const left = daysLeft(line.need_date, todayIso())
        const direct = line.request_line_id == null
        return direct || line.need_date ? (
          <>
            {/*  Sản phẩm lên trực tiếp không có yêu cầu để lấy ngày nên ghi ngay ở đây. */}
            {direct ? (
              <DateCellInput size="sm" aria-label={`Yêu cầu sẵn kho dòng ${position}`} value={line.need_date ?? ''} onChange={(need_date) => onChangeLine(index, { ...line, need_date })} />
            ) : (
              formatDate(line.need_date)
            )}
            {left && <p className={cn('text-xs', left.late ? 'text-destructive' : 'text-muted-foreground')}>{left.text}</p>}
          </>
        ) : null
      }
      case 'unit_price':
        return price.edit ? (
          <NumberInput
            aria-label={`Đơn giá gia công dòng ${position}`}
            value={line.unit_price}
            maxDecimals={4}
            placeholder="Chưa có"
            className="h-8"
            onChange={(value) => onChangeLine(index, { ...line, unit_price: value })}
          />
        ) : line.unit_price > 0 ? (
          formatUnitPrice(line.unit_price)
        ) : (
          <span className="text-muted-foreground">Chưa có</span>
        )
      case 'subtotal':
        return line.unit_price > 0 ? <span className="tabular-nums">{formatMoney(line.unit_price * line.qty_ordered)}</span> : null
      case 'actions': {
        const locked = line.receipt_count > 0
        return (
          <div className="flex items-center justify-center">
            <IconButton label={`Chi tiết dòng ${position}`} title="Chi tiết dòng" onClick={() => onOpenLine(index)}>
              <Pencil className="size-4" />
            </IconButton>
            <IconButton label={`Nhân bản dòng ${position}`} title="Nhân bản dòng" onClick={() => onDuplicateLine(index)}>
              <Copy className="size-4" />
            </IconButton>
            {lines.length > 1 && (
              <IconButton
                label={`Bỏ dòng ${position}`}
                title={locked ? 'Dòng đã có lần nhập, không bỏ được' : 'Bỏ dòng'}
                className="text-destructive"
                disabled={locked}
                onClick={() => onRemoveLine(index)}
              >
                <Trash2 className="size-4" />
              </IconButton>
            )}
          </div>
        )
      }
      default:
        return null
    }
  }

  const total = lines.reduce((sum, line) => sum + line.unit_price * line.qty_ordered, 0)

  return (
    <div className="space-y-2">
      <LinesTable
        columns={price.show ? COLUMNS_WITH_PRICE : COLUMNS}
        rows={lines}
        storageKey="production-order-form-lines-v3-need"
        rowKey={(line) => line.key}
        renderCell={renderCell}
        renderSubRow={(line) =>
          line.request_line_id != null && <RequestNote line={line} processorName={hintContext.processorName} />
        }
        title={`Danh sách sản phẩm (${lines.length} dòng)`}
        actions={actions}
        emptyMessage="Chưa có sản phẩm nào."
      />
      {price.show && total > 0 && (
        <p className="text-right text-sm">
          Tạm tính trước thuế: <b className="tabular-nums">{formatMoney(total)} đ</b>
        </p>
      )}
      <p className="text-xs text-muted-foreground">
        Đặt ít hơn số còn chờ thì phần còn lại vẫn nằm ở thẻ Chờ lên đơn. Đặt nhiều hơn thì máy nhắc, không chặn.
      </p>
    </div>
  )
}

function IconButton({
  label,
  title,
  className,
  disabled,
  onClick,
  children,
}: {
  label: string
  title: string
  className?: string
  disabled?: boolean
  onClick: () => void
  children: ReactNode
}) {
  return (
    <Button
      type="button"
      variant="ghost"
      size="icon"
      className={cn('size-8', className)}
      disabled={disabled}
      title={title}
      aria-label={label}
      onClick={onClick}
    >
      {children}
    </Button>
  )
}

/**
 * Dải chữ dưới dòng từ yêu cầu (plan điều 67): những gì người lên đơn cần đọc mà không phải mở yêu cầu. Ô Kinh doanh để
 * trống thì không hiện; nơi đề xuất khác nơi đang chọn thì chữ đỏ, đổi nơi gia công ở đầu trang là tính lại ngay.
 */
function RequestNote({ line, processorName }: { line: OrderLineDraft; processorName: string }) {
  const info = line.request_info
  const mismatch = wishMismatch(line, processorName)
  const items: [string, string | undefined][] = [
    ['Loại', info?.request_kind_label],
    ['Mã BDM BTP', info?.bdm_btp_code],
    ['Vật tư khác', specialSummary(info?.other_material_note)],
    ['NVL khách mang qua', specialSummary(info?.customer_material_note)],
    ['Yêu cầu khác', info?.note],
  ]
  return (
    <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs whitespace-normal">
      <b>{line.request_code}</b>
      {line.qty_available != null && (
        <NoteItem label="Còn chờ lên đơn">
          {formatQty(Math.max(0, line.qty_available))} {line.unit_name.toLowerCase()}
        </NoteItem>
      )}
      {line.wish_processor_name && (
        <span className={cn(mismatch && 'text-destructive')}>
          <span className={cn(!mismatch && 'text-muted-foreground')}>NCC đề xuất:</span> {line.wish_processor_name}
          {mismatch && ', khác nơi đang chọn'}
        </span>
      )}
      {items.map(([label, value]) => value && <NoteItem key={label} label={label}>{value}</NoteItem>)}
    </div>
  )
}

function NoteItem({ label, children }: { label: string; children: ReactNode }) {
  return (
    <span>
      <span className="text-muted-foreground">{label}:</span> {children}
    </span>
  )
}
