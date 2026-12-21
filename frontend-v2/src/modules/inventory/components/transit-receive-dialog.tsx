import { CircleAlert, Loader2 } from 'lucide-react'
import { useState } from 'react'

import { SUB_WAREHOUSE_KIND_CODE, TRANSIT_SHORTAGE_ACTION, TRANSIT_SHORTAGE_ACTION_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { StockDoc, StockRuleIssue, TransitReceivePayload } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'
import { displayDocNo, todayIso } from '../utils/stock-doc-form'
import {
  buildReceivePayload,
  buildReceiveRows,
  EMPTY_RECEIVE_INPUT,
  fillAllUsable,
  lastUsableSubId,
  receiveFormError,
  receiveRowError,
  shortageOf,
  summarizeReceive,
  type ReceiveRow,
  type ReceiveRowInput,
} from '../utils/transit-receive'
import { USABLE_BIN_LABEL } from '../utils/receipt-route'
import { siteSubLabel } from '../utils/warehouse-label'
import { CountedQtyInput } from './counted-qty-input'

interface TransitReceiveDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  /** Phiếu gửi, có khối `transit`. */
  doc: StockDoc
  /** Danh mục kho (để lấy kho con của kho vật lý đến). */
  warehouses: readonly Warehouse[]
  pending: boolean
  /** Lỗi máy chủ trả ở lần bấm trước, bày nguyên văn đầu hộp. */
  errors: StockRuleIssue[]
  onSubmit: (payload: TransitReceivePayload) => void
}

/**
 * Hộp *Nhận hàng tại <kho đến>* (phase-02 mục 3.3, 8; bản phác màn 6). Thân dựng trong `DialogContent` nên đóng hộp là bỏ
 * hết số đã gõ: mở lại thì ô trống như lần đầu (thủ kho phải đếm lại, không vô tình xác nhận số cũ).
 */
export function TransitReceiveDialog({ open, onOpenChange, ...props }: TransitReceiveDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-5xl">
        <ReceiveBody {...props} onClose={() => onOpenChange(false)} />
      </DialogContent>
    </Dialog>
  )
}

/** Kho con nhận được hàng dùng được ở kho đến: đang dùng, bật sổ kho, không phải Hủy, Giữ hộ (mục 6, lỗi 400). */
function receivableSubs(warehouses: readonly Warehouse[], siteId: number | null | undefined): Warehouse[] {
  if (!siteId) return []
  return warehouses.filter(
    (w) =>
      w.parent_id === siteId &&
      w.is_active &&
      w.uses_stock_ledger !== false &&
      w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.SCRAP &&
      w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.HELD,
  )
}

function ReceiveBody({
  doc,
  warehouses,
  pending,
  errors,
  onSubmit,
  onClose,
}: Omit<TransitReceiveDialogProps, 'open' | 'onOpenChange'> & { onClose: () => void }) {
  const transit = doc.transit
  const siteName = transit?.dest_site_name || 'kho đến'
  const subs = receivableSubs(warehouses, transit?.dest_site_id)
  const hasDefectSub = subs.some((w) => w.sub_kind === SUB_WAREHOUSE_KIND_CODE.DEFECT)
  //  Ô *Kho con nhận hàng dùng được* không có kho con Lỗi: phần lỗi đã có ô *Nhận lỗi* tự vào kho con Lỗi (bấm thử 15/12).
  const usableSubs = subs.filter((w) => w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.DEFECT)
  const rows = buildReceiveRows(transit?.lines ?? [], doc.lines ?? [])

  //  Kho con nhận mặc định: kho con người lập chọn làm Kho đến; không có thì kho con lần nhận trước của chuyến này đã dùng
  //  (bấm thử 15/12: lần nhận thứ hai lại gợi ý Nguyên liệu dù lần đầu đã chọn Bao bì); không có nữa thì kho con máy gợi ý
  //  (`transit.default_sub_id`, G8: một kho con cho cả lần nhận), cuối cùng là kho con Dùng được đầu tiên.
  const [toSubId, setToSubId] = useState<number | null>(() => {
    if (doc.dest_warehouse_id && usableSubs.some((w) => w.id === doc.dest_warehouse_id)) return doc.dest_warehouse_id
    const previous = lastUsableSubId(transit?.followups ?? [], usableSubs)
    if (previous) return previous
    const suggested = transit?.default_sub_id
    if (suggested && usableSubs.some((w) => w.id === suggested)) return suggested
    return usableSubs.find((w) => w.sub_kind === SUB_WAREHOUSE_KIND_CODE.USABLE)?.id ?? null
  })
  const [docDate, setDocDate] = useState(todayIso)
  const [note, setNote] = useState('')
  const [inputs, setInputs] = useState<Map<number, ReceiveRowInput>>(() => new Map())

  const inputOf = (row: ReceiveRow) => inputs.get(row.lineId) ?? EMPTY_RECEIVE_INPUT
  const patchRow = (lineId: number, patch: Partial<ReceiveRowInput>) =>
    setInputs((current) => new Map(current).set(lineId, { ...(current.get(lineId) ?? EMPTY_RECEIVE_INPUT), ...patch }))

  const defectMissing = (row: ReceiveRow) => !hasDefectSub && (inputOf(row).defect ?? 0) > 0
  const rowError = (row: ReceiveRow) =>
    receiveRowError(row, inputOf(row)) ?? (defectMissing(row) ? `${siteName} chưa có ngăn Lỗi; thêm ở màn Danh mục kho` : null)
  const formError =
    receiveFormError(rows, inputs) ??
    (rows.some((row) => defectMissing(row)) ? 'Sửa các dòng báo đỏ' : null) ??
    (toSubId === null ? 'Chọn ngăn nhận hàng dùng được' : null)
  const summary = summarizeReceive(rows, inputs)
  const toSub = subs.find((w) => w.id === toSubId)

  const submit = () => {
    if (formError || toSubId === null) return
    onSubmit(buildReceivePayload(rows, inputs, { docDate, toSubId, note }))
  }
  //  Cùng luật hộp ghi nhận hàng (demo 21/12, N3): ngăn Dùng được ghi *Dùng được* như mọi ngăn; kho cũ còn nhiều ngăn dùng được
  //  thì ghi tên ngăn để phân biệt. Tên kho đã có ở tiêu đề hộp.
  const severalUsable = usableSubs.filter((w) => w.sub_kind === SUB_WAREHOUSE_KIND_CODE.USABLE).length > 1
  const usableLabel = (sub: { name: string; sub_kind?: number }) =>
    sub.sub_kind === SUB_WAREHOUSE_KIND_CODE.USABLE && !severalUsable ? USABLE_BIN_LABEL : sub.name

  return (
    <>
      <DialogHeader>
        <DialogTitle>Nhận hàng tại {siteName}</DialogTitle>
        <DialogDescription>
          Phiếu gửi {displayDocNo(doc)} · xuất {formatDate(doc.posted_at ?? doc.doc_date)} từ{' '}
          {siteSubLabel(doc.warehouse_site_name, doc.warehouse_name, doc.warehouse_kind)}
        </DialogDescription>
      </DialogHeader>

      <div className="max-h-[65vh] space-y-3 overflow-y-auto">
        {errors.length > 0 && (
          <ul className="space-y-1.5 rounded-md border border-destructive/40 bg-red-50 p-3 text-sm text-destructive dark:bg-red-950">
            {errors.map((issue, index) => (
              <li key={`${issue.rule}-${index}`} className="flex gap-2">
                <CircleAlert className="mt-0.5 size-4 shrink-0" />
                <span>
                  {issue.line_no ? <span className="font-semibold">Dòng {issue.line_no}: </span> : null}
                  {issue.message}
                </span>
              </li>
            ))}
          </ul>
        )}

        <div className="grid gap-3 md:grid-cols-3">
          <div className="space-y-1.5">
            <Label>
              Ngày nhận<span className="text-destructive">*</span>
            </Label>
            <DatePicker value={docDate} onChange={(value) => setDocDate(value || todayIso())} />
          </div>
          <div className="space-y-1.5">
            <Label>
              Ngăn nhận hàng dùng được<span className="text-destructive">*</span>
            </Label>
            <SearchSelect
              value={toSubId ? String(toSubId) : ''}
              onChange={(value) => setToSubId(value ? Number(value) : null)}
              options={usableSubs.map((w) => ({ value: String(w.id), label: usableLabel(w) }))}
              placeholder={usableSubs.length ? 'Chọn ngăn' : `${siteName} chưa có ngăn nhận được`}
              ariaLabel="Ngăn nhận hàng dùng được"
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="receive-note">Ghi chú lúc nhận</Label>
            <Textarea id="receive-note" rows={1} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-muted-foreground">
            Ô số để trống lúc mở hộp. Bấm Đủ như phiếu để điền Nhận dùng được bằng số còn phải nhận ở mọi dòng, rồi sửa dòng khác
            thực tế.
          </span>
          <Button type="button" size="sm" variant="outline" className="ml-auto" onClick={() => setInputs(fillAllUsable(rows))}>
            Đủ như phiếu
          </Button>
        </div>

        <table className="w-full text-sm">
          <thead>
            <tr className="border-b text-left text-xs text-muted-foreground">
              <th className="py-1.5 pr-2 font-medium">Mã</th>
              <th className="py-1.5 pr-2 font-medium">Tên</th>
              <th className="py-1.5 pr-2 text-right font-medium">Đã gửi</th>
              <th className="py-1.5 pr-2 text-right font-medium">Đã nhận</th>
              <th className="py-1.5 pr-2 text-right font-medium">Còn phải nhận</th>
              <th className="w-28 py-1.5 pr-2 text-right font-medium">Nhận dùng được</th>
              <th className="w-24 py-1.5 pr-2 text-right font-medium">Nhận lỗi</th>
              <th className="py-1.5 pr-2 text-right font-medium">Còn thiếu</th>
              <th className="py-1.5 font-medium">Phần còn thiếu</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => {
              const input = inputOf(row)
              const error = rowError(row)
              const shortage = shortageOf(row, input)
              const closed = row.remaining <= 0
              return (
                <tr key={row.lineId} className="border-b align-top last:border-0">
                  <td className="py-1.5 pr-2 font-medium">{row.productCode}</td>
                  <td className="py-1.5 pr-2">
                    {row.productName}
                    {error && (
                      <p role="alert" className="text-xs text-destructive">
                        {error}
                      </p>
                    )}
                  </td>
                  <td className="py-1.5 pr-2 text-right tabular-nums">{formatQuantity(row.sent)}</td>
                  <td className="py-1.5 pr-2 text-right tabular-nums">{formatQuantity(row.done)}</td>
                  <td className="py-1.5 pr-2 text-right tabular-nums">{formatQuantity(row.remaining)}</td>
                  {closed ? (
                    <td colSpan={4} className="py-1.5 text-muted-foreground">
                      Đã nhận đủ
                    </td>
                  ) : (
                    <>
                      <td className="py-1.5 pr-2">
                        <CountedQtyInput
                          value={input.usable}
                          onChange={(value) => patchRow(row.lineId, { usable: value })}
                          ariaLabel={`Nhận dùng được dòng ${row.lineNo}`}
                          placeholder=""
                          invalid={shortage < 0}
                          className={cn('h-8 text-right', shortage < 0 && 'border-destructive')}
                        />
                      </td>
                      <td className="py-1.5 pr-2">
                        <CountedQtyInput
                          value={input.defect}
                          onChange={(value) => patchRow(row.lineId, { defect: value })}
                          ariaLabel={`Nhận lỗi dòng ${row.lineNo}`}
                          placeholder=""
                          invalid={shortage < 0 || defectMissing(row)}
                          className={cn('h-8 text-right', (shortage < 0 || defectMissing(row)) && 'border-destructive')}
                        />
                      </td>
                      <td className={cn('py-1.5 pr-2 text-right tabular-nums', shortage !== 0 && 'font-semibold text-destructive')}>
                        {formatQuantity(shortage)}
                      </td>
                      <td className="py-1.5">
                        {shortage > 0 ? (
                          <ShortageChoice
                            lineNo={row.lineNo}
                            value={input.shortageAction}
                            onChange={(value) => patchRow(row.lineId, { shortageAction: value })}
                          />
                        ) : (
                          <span className="text-muted-foreground">{shortage === 0 ? 'Đủ' : ''}</span>
                        )}
                      </td>
                    </>
                  )}
                </tr>
              )
            })}
          </tbody>
        </table>
        <p className="text-xs text-muted-foreground">
          Còn thiếu = còn phải nhận trừ dùng được trừ lỗi. Còn thiếu lớn hơn 0 thì phải chọn cách: Vẫn còn đang đi (xe sau chở
          tiếp, lần sau bấm Nhận hàng nhận tiếp) hoặc Hao hụt (mất, vỡ dọc đường; kho tổng giảm). Hàng lỗi vào ngăn Lỗi của{' '}
          {siteName}.
        </p>

        <div className="rounded-md border bg-muted/40 p-3 text-sm">
          <p className="font-medium">Máy sẽ lập khi bấm Xác nhận nhận hàng:</p>
          <ul className="mt-1 list-disc space-y-0.5 pl-5">
            {summary.usable > 0 && (
              <li>
                Phiếu nhận {formatQuantity(summary.usable)} vào {toSub ? `ngăn ${usableLabel(toSub)} của ${siteName}` : 'ngăn nhận'},
                giá theo phiếu gửi.
              </li>
            )}
            {summary.defect > 0 && <li>Phiếu nhận {formatQuantity(summary.defect)} vào ngăn Lỗi của {siteName}.</li>}
            {summary.loss > 0 && <li>Phiếu xuất hao hụt {formatQuantity(summary.loss)} ở Đang vận chuyển.</li>}
            {summary.inTransit > 0 && <li>Còn {formatQuantity(summary.inTransit)} vẫn đang đi, phiếu gửi giữ trạng thái Đang vận chuyển.</li>}
            {summary.undecided > 0 && <li>Còn {formatQuantity(summary.undecided)} chưa chọn cách xử lý.</li>}
            {summary.usable + summary.defect + summary.loss === 0 && <li>Chưa có số nào.</li>}
          </ul>
        </div>
      </div>

      <DialogFooter className="items-center">
        {formError && <span className="mr-auto text-xs text-muted-foreground">{formError}</span>}
        <Button type="button" variant="outline" onClick={onClose}>
          Để sau
        </Button>
        <Button type="button" onClick={submit} disabled={pending || Boolean(formError)}>
          {pending && <Loader2 className="size-4 animate-spin" />}
          Xác nhận nhận hàng
        </Button>
      </DialogFooter>
    </>
  )
}

/** Hai nút chọn cách xử lý phần còn thiếu (bắt buộc chọn một); nút bấm thay ô chọn để thủ kho một chạm. */
function ShortageChoice({ lineNo, value, onChange }: { lineNo: number; value: number | null; onChange: (value: number) => void }) {
  return (
    <div role="radiogroup" aria-label={`Phần còn thiếu dòng ${lineNo}`} className="flex flex-wrap gap-1">
      {TRANSIT_SHORTAGE_ACTION.map((option) => {
        const code = Number(option.value)
        const checked = value === code
        return (
          <Button
            key={option.value}
            type="button"
            role="radio"
            aria-checked={checked}
            size="sm"
            variant={checked ? 'default' : 'outline'}
            className={cn('h-7 px-2 text-xs', checked && code === TRANSIT_SHORTAGE_ACTION_CODE.LOSS && 'bg-destructive hover:bg-destructive/90')}
            onClick={() => onChange(code)}
          >
            {option.label}
          </Button>
        )
      })}
    </div>
  )
}
