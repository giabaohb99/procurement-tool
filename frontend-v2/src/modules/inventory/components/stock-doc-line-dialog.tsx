import { Trash2 } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { Button } from '@/shared/ui/button'
import { CopyButton } from '@/shared/ui/copy-button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { LineAttachments } from '@/modules/procurement/components/line-attachments'
import type { ProductBrandOption, UnitOption } from '../api/stock-catalog-api'
import type { ReceiptRouteLine, StockDocLineDraft } from '../types/stock-doc'
import { effectiveQty, formatStockQty, HIDDEN_STOCK_HINT, hidesStock, type LineStockView } from '../utils/stock-doc-form'
import {
  buildStockDocLineColumns,
  getStockDocLineLayout,
  isLineEntryOpen,
  renderStockDocLineField,
} from './stock-doc-line-fields'

/**
 * Nhóm ô trong hộp, theo thứ tự đọc; nhóm sau ngăn bằng một đường kẻ như hộp dòng ĐMH. Ô không có trong bộ cột của loại
 * phiếu này (hay bị che giá) thì tự rơi, nhóm không còn ô nào thì bỏ cả nhóm.
 */
const FIELD_GROUPS: { title: string; keys: string[] }[] = [
  { title: 'Hàng', keys: ['unit', 'brand', 'condition', 'target_sub', 'lot', 'to_brand', 'to_condition'] },
  { title: 'Số lượng', keys: ['book_qty', 'counted_qty', 'qty_requested', 'qty', 'entry_unit', 'entry_qty', 'entry_factor', 'qty_before', 'qty_after'] },
  { title: 'Giá và tiền', keys: ['entry_unit_cost', 'unit_cost', 'vat_rate', 'amount', 'sale_price', 'sale_amount'] },
  { title: 'Đóng gói', keys: ['pack_qty', 'pack_size'] },
  { title: 'Ghi chú', keys: ['note'] },
]

/** Ô của phần nhập theo đơn vị khác: phần đó đóng thì bỏ, không bày ô trống vô nghĩa. */
const ENTRY_KEYS = new Set(['entry_qty', 'entry_factor', 'entry_unit_cost'])
/** Ô bày cả hàng ngang của lưới hai cột. */
const WIDE_KEYS = new Set(['note', 'entry_unit'])
/** Ô luôn chỉ xem (máy chủ điền), kể cả khi phiếu sửa được. */
const ALWAYS_READ_ONLY = new Set(['unit', 'lot', 'amount', 'sale_amount', 'qty_before', 'qty_after', 'book_qty', 'target_sub'])

interface StockDocLineDialogProps {
  /** Dòng đang mở; `null` = hộp đóng. */
  line: StockDocLineDraft | null
  /** Vị trí dòng trong phiếu (từ 0), để ghi tiêu đề *Dòng 3*. */
  index: number
  docType: number
  /** Mọi dòng của phiếu: bố cục ô (có cột giá, thành tiền không) tính trên cả phiếu, y như bảng. */
  lines: readonly StockDocLineDraft[]
  editable: boolean
  saleLine: boolean
  brands: readonly ProductBrandOption[]
  units: readonly UnitOption[]
  stock?: LineStockView
  onOpenChange: (open: boolean) => void
  /** Mỗi lần sửa một ô: ghi thẳng vào đúng dòng của biểu mẫu (lưu phiếu vẫn bằng nút Lưu của trang), như hộp dòng ĐMH. */
  onChange: (line: StockDocLineDraft) => void
  onDelete: () => void
  /** Được gắn / gỡ tệp của dòng (quyền `stock_doc.write`); phiếu đã xác nhận vẫn gắn được vì tệp không đổi tồn. */
  canManageFiles?: boolean
  /** Đếm mù (công tắc *Ẩn tồn sổ* của trang): giấu tồn sổ, số chênh của dòng đếm, tồn trước, tồn sau. */
  hideBook?: boolean
  /** D18: người xem không được xem giá của phiếu, bỏ nhóm *Giá và tiền* kể cả khi đang sửa. */
  hideMoney?: boolean
  /** Phiếu nhập nháp ở kho vật lý (plan 261216): ô tình trạng ba mục, ô chỉ xem *Vào kho con*. */
  routeBySite?: boolean
  /** Kho con máy xếp cho dòng đang mở. */
  route?: ReceiptRouteLine
  /** Màn có hỏi `receipt-route` không; `false` (thiếu quyền) thì ô *Vào kho con* hiện gạch ngang. */
  routing?: boolean
}

/**
 * Hộp xem / sửa chi tiết MỘT dòng phiếu kho (M2), chép khung hộp dòng Đơn mua hàng (`purchase-order-line-dialog.tsx`):
 * đầu và chân đứng yên, thân cuộn, ô xếp lưới hai cột, nhóm sau ngăn bằng đường kẻ.
 *
 * Ô và luật ẩn lấy từ `stock-doc-line-fields.tsx` (cùng nguồn với bảng), nên ô bảng ẩn theo loại phiếu hay vì máy chủ không
 * trả giá (người thiếu quyền xem giá) thì hộp cũng ẩn. Phiếu sửa được: gõ tới đâu ghi vào dòng tới đó, *Xong* chỉ đóng hộp;
 * phiếu đã xác nhận / đã hủy: chỉ xem, kèm tồn trước / tồn sau nếu đã kiểm tồn.
 */
export function StockDocLineDialog({
  line,
  index,
  docType,
  lines,
  editable,
  saleLine,
  brands,
  units,
  stock,
  onOpenChange,
  onChange,
  onDelete,
  canManageFiles = false,
  hideBook = false,
  hideMoney = false,
  routeBySite = false,
  route,
  routing = true,
}: StockDocLineDialogProps) {
  const open = line !== null
  const [entryOpened, setEntryOpened] = useState(false)
  //  Mở dòng khác thì đóng lại phần nhập theo đơn vị khác. Không theo dõi `line`: dòng đổi sau mỗi lần gõ.
  const openedLineChanged = useHasChanged(open ? index : -1)
  if (openedLineChanged) setEntryOpened(false)

  if (!line) return <Dialog open={false} onOpenChange={onOpenChange} />

  const layout = getStockDocLineLayout(docType, lines, editable, saleLine, hideBook, hideMoney, routeBySite)
  //  Dòng đếm: số lượng hiện ở đầu hộp là số đếm (số chênh để lộ tồn sổ khi đếm mù).
  const headlineQty = line.is_count_line ? line.counted_qty : effectiveQty(line)
  const shownStock = layout.hideBook ? undefined : stock
  const headerByKey = new Map(buildStockDocLineColumns(layout).map((column) => [column.key, column.header]))
  const rowLabel = `dòng ${index + 1}`
  const entryOpen = isLineEntryOpen(line, entryOpened)

  const renderField = (key: string): ReactNode => {
    const header = headerByKey.get(key)
    if (header === undefined) return null
    if (ENTRY_KEYS.has(key) && !entryOpen) return null
    if ((key === 'qty_before' || key === 'qty_after') && !shownStock) return null
    const required = header.endsWith(' *')
    const label = required ? header.slice(0, -2) : header
    const fieldEditable = editable && !ALWAYS_READ_ONLY.has(key)
    const content = renderStockDocLineField(key, line, {
      layout,
      editable,
      brands,
      units,
      stock: shownStock,
      rowLabel,
      route,
      routing,
      entryOpen,
      onOpenEntry: () => setEntryOpened(true),
      onCloseEntry: () => setEntryOpened(false),
      update: (patch) => onChange({ ...line, ...patch }),
    })
    return (
      <div key={key} className={cn('min-w-0 space-y-1.5', WIDE_KEYS.has(key) && 'md:col-span-2')}>
        <Label className={cn(!fieldEditable && 'text-muted-foreground')}>
          {label}
          {required && fieldEditable && <RequiredMark />}
        </Label>
        {fieldEditable ? content : <ReadOnlyValue className="tabular-nums">{content}</ReadOnlyValue>}
      </div>
    )
  }

  const extra = extraInfo(line)
  const groups = FIELD_GROUPS.map((group) => ({ title: group.title, fields: group.keys.map(renderField).filter(Boolean) })).filter(
    (group) => group.fields.length > 0,
  )

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      {/*  Khung chép hộp dòng ĐMH: `max-w-*!` thắng `sm:max-w-lg` của `DialogContent`; đầu và chân đứng yên, chỉ thân
           cuộn, để nút Xong / Đóng luôn trong tầm mắt kể cả khi phiếu nhập đủ cột cao hơn màn hình. */}
      <DialogContent className="flex max-h-[92dvh] w-[96vw] max-w-[1200px]! flex-col overflow-hidden">
        <DialogHeader className="-mx-6 shrink-0 border-b px-6 pb-3">
          <DialogTitle>
            Dòng {index + 1}: {line.product_name || line.product_code || 'Chưa chọn mã hàng'}
          </DialogTitle>
          <DialogDescription>
            {line.is_count_line ? (headlineQty === null ? 'Chưa đếm' : `Đếm ${formatQuantity(headlineQty)}`) : formatQuantity(headlineQty)}{' '}
            {line.unit_name}
            {shownStock && (
              <span title={hidesStock(shownStock.before, shownStock.after) ? HIDDEN_STOCK_HINT : undefined}>
                {` · Tồn trước ${formatStockQty(shownStock.before)} · Tồn sau ${formatStockQty(shownStock.after)}`}
              </span>
            )}
            {editable ? ' · Sửa tới đâu ghi vào phiếu tới đó; phiếu chỉ lưu khi bấm Lưu của trang.' : ' · Phiếu không còn sửa được, hộp chỉ để xem.'}
          </DialogDescription>
        </DialogHeader>

        {/*  Chặn Enter trong ô nhập: hộp nằm trong trang có biểu mẫu, Enter không được làm gì ngoài ý muốn. */}
        <div
          className="-mx-6 grid min-h-0 flex-1 grid-cols-[minmax(0,1fr)] gap-4 overflow-y-auto px-6 py-1"
          onKeyDown={(event) => {
            if (event.key === 'Enter' && event.target instanceof HTMLInputElement) event.preventDefault()
          }}
        >
          <section aria-label="Mã hàng" className="grid min-w-0 gap-x-4 gap-y-3 md:grid-cols-2">
            <div className="min-w-0 space-y-1.5 md:col-span-2">
              <Label className={cn(!editable && 'text-muted-foreground')}>
                Mã hàng
                {editable && <RequiredMark />}
              </Label>
              {editable ? (
                renderStockDocLineField('product', line, {
                  layout,
                  editable,
                  brands,
                  units,
                  stock: shownStock,
                  rowLabel,
                  entryOpen,
                  onOpenEntry: () => setEntryOpened(true),
                  onCloseEntry: () => setEntryOpened(false),
                  update: (patch) => onChange({ ...line, ...patch }),
                })
              ) : (
                //  Chỉ xem nhưng phải lấy ra được để tra cứu: chép bằng nút cho chắc (như ĐMH).
                <div className="flex min-w-0 items-center gap-1">
                  <ReadOnlyValue className="min-w-0 flex-1">{line.product_code}</ReadOnlyValue>
                  <CopyButton value={line.product_code} label="mã hàng" className="size-8" />
                </div>
              )}
            </div>
            <div className="min-w-0 space-y-1.5 md:col-span-2">
              <Label className="text-muted-foreground">Tên hàng</Label>
              <ReadOnlyValue multiline>{line.product_name}</ReadOnlyValue>
            </div>
          </section>

          {groups.map((group) => (
            <section
              key={group.title}
              aria-label={group.title}
              className="grid min-w-0 gap-x-4 gap-y-3 border-t pt-4 md:grid-cols-2"
            >
              {group.fields}
            </section>
          ))}

          {extra.length > 0 && (
            <section aria-label="Thông tin khác" className="grid min-w-0 gap-x-4 gap-y-3 border-t pt-4 md:grid-cols-2">
              {extra.map((item) => (
                <div key={item.label} className="min-w-0 space-y-1.5">
                  <Label className="text-muted-foreground">{item.label}</Label>
                  <ReadOnlyValue>{item.value}</ReadOnlyValue>
                </div>
              ))}
            </section>
          )}

          {/*  Tệp của dòng treo vào id dòng: dòng chưa lưu chưa có id nên chỉ nhắc lưu phiếu trước. */}
          {line.id ? (
            <LineAttachments
              entity="stock_doc_line"
              lineId={line.id}
              canManage={canManageFiles}
              pendingFiles={NO_PENDING_FILES}
              onPendingFilesChange={ignorePendingFiles}
              title="Tệp đính kèm của dòng"
            />
          ) : (
            <p className="border-t pt-4 text-xs text-muted-foreground">Lưu phiếu xong mới gắn được tệp cho dòng này.</p>
          )}
        </div>

        <DialogFooter className="-mx-6 shrink-0 border-t px-6 pt-3">
          {editable ? (
            <>
              <Button
                type="button"
                variant="outline"
                className="text-destructive sm:mr-auto"
                onClick={() => {
                  onDelete()
                  onOpenChange(false)
                }}
              >
                <Trash2 className="size-4" />
                Xóa dòng
              </Button>
              <Button type="button" onClick={() => onOpenChange(false)}>
                Xong
              </Button>
            </>
          ) : (
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Đóng
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

//  Dòng đã lưu thì tải tệp lên ngay, không cần hàng chờ của `LineAttachments`.
const NO_PENDING_FILES: File[] = []
const ignorePendingFiles = () => {}

/** Ô máy chủ trả mà màn không sửa (giữ nguyên khi lưu): bày để xem cho đủ. */
function extraInfo(line: StockDocLineDraft): { label: string; value: string }[] {
  const out: { label: string; value: string }[] = []
  const agedFrom = line.preserved.aged_from
  if (typeof agedFrom === 'string' && agedFrom) out.push({ label: 'Ngày hàng về (tồn ban đầu)', value: formatDate(agedFrom) })
  const sourceLine = line.preserved.source_line_id
  if (typeof sourceLine === 'number' && sourceLine > 0) out.push({ label: 'Lần giao ĐMH', value: `Lần giao #${sourceLine}` })
  return out
}
