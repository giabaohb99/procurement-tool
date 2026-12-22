import { CircleAlert, Loader2, TriangleAlert } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ConfirmLineQty, StockPreviewResult, StockRuleIssue } from '../types/stock-doc'
import { actualQtyAfter, actualQtyError, changedActualLines, type ActualQtyRow } from '../utils/actual-qty'
import { formatStockQty, hasBlockingErrors, HIDDEN_STOCK_HINT, toNumber } from '../utils/stock-doc-form'
import { CountedQtyInput } from './counted-qty-input'

interface StockConfirmDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  /** Kết quả xem trước (hoặc kết quả xác nhận bị chặn / còn cảnh báo). `null` khi đang tải. */
  result: StockPreviewResult | null
  /** Mã hàng theo id dòng, để bảng tóm tắt ghi mã thay vì số dòng trơn. */
  productCodeByLine: Map<number, string>
  /** Lô, hạn dùng, số seri theo id dòng (`buildConfirmLineNotes`), in nhỏ dưới mã hàng; rỗng thì không in. */
  noteByLine?: Map<number, string>
  /** Tên kho theo id, phiếu chuyển có hai kho. */
  warehouseNameById: Map<number, string>
  pending: boolean
  /** `lines`: các dòng có ô *Thực xuất* khác số trên phiếu; rỗng khi không sửa hoặc phiếu không có cột này. */
  onAgree: (lines: ConfirmLineQty[]) => void
  /**
   * Dòng của cột *Thực xuất* (phase-02 mục 3.2): chỉ truyền cho phiếu do thủ kho kho đi xác nhận (`usesActualQty`). Có thì
   * bảng thành *SL yêu cầu · Thực xuất · Tồn trước · Tồn sau* của kho đi.
   */
  actualRows?: ActualQtyRow[]
  title?: string
  description?: string
  /** Câu nhắc đầu hộp, ví dụ máy vừa chọn lại lô lúc xác nhận nên có cảnh báo mới (R3). */
  notice?: string | null
}

/**
 * Hộp thoại XÁC NHẬN phiếu kho (mục 5 tệp 05): tóm tắt tồn trước, thay đổi, tồn sau từng dòng và các cảnh báo; bấm
 * *Đồng ý xác nhận* mới ghi sổ. Có lỗi chặn thì hộp chỉ nêu lỗi, KHÔNG có nút đồng ý — câu lỗi là nguyên văn máy chủ trả. Kể cả
 * phiếu có cột *Thực xuất* (demo dev 21/12: hộp *Chưa xác nhận được phiếu* vẫn hiện nút đồng ý): bảng còn đó nhưng chỉ xem, người
 * dùng đóng hộp, sửa phiếu rồi xác nhận lại. Chỉ có cảnh báo thì mới được đồng ý.
 *
 * Phần thân dựng trong `DialogContent` nên đóng hộp là bỏ hết số *Thực xuất* đã gõ; mở lại điền sẵn bằng số trên phiếu.
 */
export function StockConfirmDialog({ open, onOpenChange, ...props }: StockConfirmDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className={cn(props.actualRows ? 'sm:max-w-3xl' : 'sm:max-w-2xl')}>
        <ConfirmBody {...props} onClose={() => onOpenChange(false)} />
      </DialogContent>
    </Dialog>
  )
}

function ConfirmBody({
  result,
  productCodeByLine,
  noteByLine,
  warehouseNameById,
  pending,
  onAgree,
  actualRows,
  title,
  description,
  notice,
  onClose,
}: Omit<StockConfirmDialogProps, 'open' | 'onOpenChange'> & { onClose: () => void }) {
  const blocked = hasBlockingErrors(result)
  //  Chỉ giữ số NGƯỜI DÙNG ĐÃ GÕ. Không chép sẵn số trên phiếu lúc mở hộp: hộp có thể dựng khi phiếu chưa nạp lại sau lần lưu
  //  (phiếu sao chép sửa 300 thành 30 rồi bấm Xác nhận), chép sẵn thì ô giữ số cũ 300 và báo lỗi (demo 21/12, N17).
  const [actual, setActual] = useState<Map<number, number | null>>(() => new Map())
  //  Dòng chưa gõ thì lấy số trên phiếu đang có, theo phiếu mới nhất.
  const valueOf = (row: ActualQtyRow) => (actual.has(row.lineId) ? (actual.get(row.lineId) ?? null) : row.requested)
  const actualInvalid = (actualRows ?? []).some((row) => actualQtyError(row, valueOf(row)) !== null)

  const agree = () => {
    if (!actualRows) {
      onAgree([])
      return
    }
    const values = new Map(actualRows.map((row) => [row.lineId, valueOf(row)]))
    onAgree(changedActualLines(actualRows, values))
  }

  return (
    <>
      <DialogHeader>
        <DialogTitle>{blocked ? 'Chưa xác nhận được phiếu' : (title ?? 'Xác nhận phiếu kho')}</DialogTitle>
        <DialogDescription>
          {blocked
            ? 'Sửa các lỗi dưới đây rồi xác nhận lại. Phiếu vẫn là nháp, tồn chưa đổi.'
            : (description ?? 'Đọc lại tồn trước, tồn sau và cảnh báo. Đồng ý thì phiếu có số chính thức và tồn đổi ngay.')}
        </DialogDescription>
      </DialogHeader>

      {!result ? (
        <p className="flex items-center gap-2 py-6 text-sm text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Đang tính tồn...
        </p>
      ) : (
        <div className="max-h-[60vh] space-y-3 overflow-y-auto">
          {notice && !blocked && (
            <p role="status" className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm text-warning">
              {notice}
            </p>
          )}
          <IssueList issues={result.errors} tone="error" />
          <IssueList issues={result.warnings} tone="warning" />
          {/*  Bị chặn mà phiếu có cột Thực xuất vẫn giữ bảng (chỉ xem) để thấy số nào gây lỗi; sửa thì đóng hộp, xác nhận lại. */}
          {actualRows && actualRows.length > 0 ? (
            <ActualQtyTable
              rows={actualRows}
              noteByLine={noteByLine}
              valueOf={valueOf}
              readOnly={blocked}
              onChange={(lineId, value) => setActual((current) => new Map(current).set(lineId, value))}
            />
          ) : (
            !blocked && result.lines.length > 0 && (
              <LegTable
                result={result}
                productCodeByLine={productCodeByLine}
                noteByLine={noteByLine}
                warehouseNameById={warehouseNameById}
              />
            )
          )}
        </div>
      )}

      <DialogFooter>
        <Button type="button" variant="outline" onClick={onClose}>
          {blocked ? 'Đóng' : 'Hủy'}
        </Button>
        {result && !blocked && (
          <Button type="button" onClick={agree} disabled={pending || actualInvalid}>
            {pending && <Loader2 className="size-4 animate-spin" />}
            Đồng ý xác nhận
          </Button>
        )}
      </DialogFooter>
    </>
  )
}

function LineNote({ text }: { text?: string }) {
  return text ? <p className="text-xs font-normal break-words text-muted-foreground">{text}</p> : null
}

function ActualQtyTable({
  rows,
  noteByLine,
  valueOf,
  readOnly,
  onChange,
}: {
  rows: ActualQtyRow[]
  noteByLine?: Map<number, string>
  valueOf: (row: ActualQtyRow) => number | null
  /** Phiếu đang bị chặn: ô Thực xuất chỉ in số, không cho gõ (không có nút đồng ý để gửi số đó đi). */
  readOnly: boolean
  onChange: (lineId: number, value: number | null) => void
}) {
  return (
    <div className="space-y-2">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b text-left text-xs text-muted-foreground">
            <th className="py-1.5 pr-2 font-medium">Mã</th>
            <th className="py-1.5 pr-2 font-medium">Tên</th>
            <th className="py-1.5 pr-2 text-right font-medium">Số thực trên phiếu</th>
            <th className="w-32 py-1.5 pr-2 text-right font-medium">Thực xuất</th>
            <th className="py-1.5 pr-2 text-right font-medium">Tồn trước</th>
            <th className="py-1.5 text-right font-medium">Tồn sau</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => {
            const value = valueOf(row)
            const error = actualQtyError(row, value)
            const after = actualQtyAfter(row, value)
            const short = !error && value !== null && value < row.requested ? row.requested - value : 0
            return (
              <tr key={row.lineId} className="border-b align-top last:border-0">
                <td className="py-1.5 pr-2 font-medium">{row.productCode}</td>
                <td className="py-1.5 pr-2">
                  {row.productName}
                  <LineNote text={noteByLine?.get(row.lineId)} />
                  {error && (
                    <p role="alert" className="text-xs text-destructive">
                      {error}
                    </p>
                  )}
                  {short > 0 && <p className="text-xs text-amber-700 dark:text-amber-400">Bốc thiếu {formatQuantity(short)}</p>}
                </td>
                <td className="py-1.5 pr-2 text-right tabular-nums">
                  {formatQuantity(row.requested)} <span className="text-xs text-muted-foreground">{row.unitName}</span>
                </td>
                <td className={cn('py-1.5 pr-2', readOnly && 'text-right tabular-nums')}>
                  {readOnly ? (
                    formatQuantity(value)
                  ) : (
                  <CountedQtyInput
                    value={value}
                    onChange={(next) => onChange(row.lineId, next)}
                    ariaLabel={`Thực xuất dòng ${row.lineNo}`}
                    placeholder="Số thực bốc"
                    invalid={Boolean(error)}
                    className={cn('h-8 text-right', error && 'border-destructive')}
                  />
                  )}
                </td>
                <StockQtyCell value={row.before} row={row} className="pr-2" />
                <StockQtyCell
                  value={after}
                  row={row}
                  className={cn('font-semibold', after !== null && after < 0 && 'text-destructive')}
                />
              </tr>
            )
          })}
        </tbody>
      </table>
      {!readOnly && (
      <p className="text-xs text-muted-foreground">
        Ô Thực xuất điền sẵn bằng cột Số thực của dòng trên phiếu, sửa được: lớn hơn 0, không lớn hơn số đó, không vượt tồn.
        Bỏ hẳn một dòng thì người lập sửa phiếu.
      </p>
      )}
    </div>
  )
}

/**
 * Ô tồn của bảng *Thực xuất*: có số thì in số; máy chủ CHE tồn thì gạch kèm câu *không có quyền*; chưa tính (lần xác nhận bị
 * trả 400 không kèm tồn) thì ghi *chưa tính*; tồn trước biết mà ô Thực xuất chưa hợp lệ thì để trống.
 */
function StockQtyCell({ value, row, className }: { value: number | null; row: ActualQtyRow; className?: string }) {
  let content: ReactNode = formatStockQty(value)
  let title: string | undefined
  if (value === null) {
    if (row.beforeHidden) title = HIDDEN_STOCK_HINT
    else if (row.before === null) {
      content = <span className="text-xs font-normal text-muted-foreground">chưa tính</span>
      title = 'Máy chủ chưa tính tồn cho lần này; sửa lỗi rồi xác nhận lại để xem tồn'
    } else content = ''
  }
  return (
    <td className={cn('py-1.5 text-right tabular-nums', className)} title={title}>
      {content}
    </td>
  )
}

function LegTable({
  result,
  productCodeByLine,
  noteByLine,
  warehouseNameById,
}: {
  result: StockPreviewResult
  productCodeByLine: Map<number, string>
  noteByLine?: Map<number, string>
  warehouseNameById: Map<number, string>
}) {
  return (
    <table className="w-full text-sm">
      <thead>
        <tr className="border-b text-left text-xs text-muted-foreground">
          <th className="py-1.5 pr-2 font-medium">Dòng</th>
          <th className="py-1.5 pr-2 font-medium">Mã hàng</th>
          <th className="py-1.5 pr-2 font-medium">Kho</th>
          <th className="py-1.5 pr-2 text-right font-medium">Tồn trước</th>
          <th className="py-1.5 pr-2 text-right font-medium">Thay đổi</th>
          <th className="py-1.5 text-right font-medium">Tồn sau</th>
        </tr>
      </thead>
      <tbody>
        {result.lines.map((leg, index) => {
          const before = toNumber(leg.qty_before)
          const after = toNumber(leg.qty_after)
          //  Tồn bị giấu: số thay đổi cũng gạch, vì người gõ số đếm trừ ngược ra được tồn sổ.
          //  Máy chủ che riêng `qty_change` (dòng đếm) cũng là giấu: null không bao giờ thành 0.
          const change = before === null || after === null ? null : toNumber(leg.qty_change)
          return (
            <tr key={`${leg.line_id}-${index}`} className="border-b last:border-0">
              <td className="py-1.5 pr-2 tabular-nums">{leg.line_no}</td>
              <td className="py-1.5 pr-2 font-medium">
                {productCodeByLine.get(leg.line_id) ?? ''}
                <LineNote text={noteByLine?.get(leg.line_id)} />
              </td>
              <td className="py-1.5 pr-2 text-muted-foreground">{warehouseNameById.get(leg.warehouse_id) ?? ''}</td>
              <td className="py-1.5 pr-2 text-right tabular-nums" title={before === null ? HIDDEN_STOCK_HINT : undefined}>
                {formatStockQty(before)}
              </td>
              <td
                className={cn('py-1.5 pr-2 text-right tabular-nums', change !== null && change < 0 && 'text-orange-700 dark:text-orange-400')}
                title={change === null ? HIDDEN_STOCK_HINT : undefined}
              >
                {change !== null && change > 0 ? '+' : ''}
                {formatStockQty(change)}
              </td>
              <td
                className={cn('py-1.5 text-right font-semibold tabular-nums', after !== null && after < 0 && 'text-destructive')}
                title={after === null ? HIDDEN_STOCK_HINT : undefined}
              >
                {formatStockQty(after)}
              </td>
            </tr>
          )
        })}
      </tbody>
    </table>
  )
}

function IssueList({ issues, tone }: { issues: StockRuleIssue[]; tone: 'error' | 'warning' }) {
  if (!issues.length) return null
  const Icon = tone === 'error' ? CircleAlert : TriangleAlert
  return (
    <ul
      className={cn(
        'space-y-1.5 rounded-md border p-3 text-sm',
        tone === 'error'
          ? 'border-destructive/40 bg-red-50 text-destructive dark:bg-red-950'
          : 'border-amber-300 bg-amber-50 text-amber-900 dark:bg-amber-950 dark:text-amber-200',
      )}
    >
      {issues.map((issue, index) => (
        <li key={`${issue.rule}-${index}`} className="flex gap-2">
          <Icon className="mt-0.5 size-4 shrink-0" />
          <span>
            {issue.line_no ? <span className="font-semibold">Dòng {issue.line_no}: </span> : null}
            {issue.message}
          </span>
        </li>
      ))}
    </ul>
  )
}
