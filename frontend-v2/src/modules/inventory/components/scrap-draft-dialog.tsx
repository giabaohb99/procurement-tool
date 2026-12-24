import { X } from 'lucide-react'
import { useRef, useState, type KeyboardEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'
import { readBlockedResult } from '../api/stock-api'
import { useCreateScrapDraft } from '../hooks/use-stock-docs'
import type { SubWarehouse, WarehouseSite } from '../types/warehouse-site'
import { todayIso } from '../utils/receipt-form'
import {
  buildScrapPayload,
  computeScrapLineValue,
  describeScrapQtyError,
  findScrapSubs,
  sumScrapLines,
  type ScrapLineDraft,
  type ScrapPick,
} from '../utils/scrap-selection'
import { formatBrandName } from '../utils/stock-brand'
import { siteSubLabelIn } from '../utils/warehouse-label'

/** Trần ô Lý do, cùng `ScrapDraftIn.note` (tối đa 500). */
const NOTE_MAX = 500

/** Bỏ lỗi máy chủ của một dòng khi người dùng sửa số hoặc bỏ dòng đó. */
function dropKey(errors: Record<string, string>, key: string): Record<string, string> {
  const next = { ...errors }
  delete next[key]
  return next
}

interface ScrapDraftDialogProps {
  site: WarehouseSite
  fromSub: SubWarehouse | null
  /** Tên công ty của các dòng đã chọn (thanh chọn đã tính sẵn). */
  companyName: string
  /** Dòng đã tick; `null` là hộp đóng. */
  picks: ScrapPick[] | null
  /** Người xem được giá: quyền `stock_value.read` và máy chủ trả `can_see_value`. */
  showValue: boolean
  onClose: () => void
  /** Lập xong: nơi gọi bỏ chọn. Hộp tự đóng và mở phiếu vừa lập. */
  onCreated: () => void
}

/**
 * Hộp *Lập phiếu chuyển hủy* (phase-02 mục 11.1, bản phác `v-scrap`): các dòng tồn đã tick của một kho con, một công ty thành
 * MỘT phiếu chuyển dạng hủy NHÁP sang kho con Hủy của cùng kho vật lý (`POST /api/stock/docs/scrap-draft`). Hàng chưa đổi chỗ;
 * thủ kho xác nhận sau.
 *
 * Số mặc định bằng hết tồn (chủ dự án muốn nhanh); chống nhầm bằng tổng số lượng và giá trị luôn hiện dưới bảng, nhãn *Hủy hết
 * tồn của dòng*, và bước xác nhận của thủ kho. Không dùng `<form>`: Enter trong ô số không gửi gì.
 */
export function ScrapDraftDialog({ site, fromSub, companyName, picks, showValue, onClose, onCreated }: ScrapDraftDialogProps) {
  return (
    <Dialog open={picks !== null && fromSub !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent closeLabel="Đóng" className="sm:max-w-4xl">
        {picks !== null && fromSub !== null && (
          <ScrapDraftBody
            site={site}
            fromSub={fromSub}
            companyName={companyName}
            picks={picks}
            showValue={showValue}
            onClose={onClose}
            onCreated={onCreated}
          />
        )}
      </DialogContent>
    </Dialog>
  )
}

interface ScrapDraftBodyProps extends Omit<ScrapDraftDialogProps, 'picks' | 'fromSub'> {
  fromSub: SubWarehouse
  picks: ScrapPick[]
}

function ScrapDraftBody({ site, fromSub, companyName, picks, showValue, onClose, onCreated }: ScrapDraftBodyProps) {
  const navigate = useNavigate()
  const create = useCreateScrapDraft()
  const scrapSubs = findScrapSubs(site)
  const [toId, setToId] = useState(scrapSubs[0] ? String(scrapSubs[0].id) : '')
  const [docDate, setDocDate] = useState(() => todayIso())
  //  Số lúc mở hộp bằng hết tồn của dòng (mục 11.2); máy kiểm lại lúc lập.
  const [lines, setLines] = useState<ScrapLineDraft[]>(() =>
    picks.map((pick) => ({ key: pick.key, row: pick.row, qty: Number(pick.row.qty) })),
  )
  const [note, setNote] = useState('')
  const [tried, setTried] = useState(false)
  const [errors, setErrors] = useState<string[]>([])
  //  Lỗi máy chủ gắn vào dòng (`line_no` đếm từ 1 theo thứ tự dòng gửi đi).
  const [lineErrors, setLineErrors] = useState<Record<string, string>>({})
  const sending = useRef(false)
  //  Ngăn Dùng được ghi tên kho vật lý (bao-CR-810 rút gọn kho con), ngăn khác *Kho › Ngăn*.
  const subLabel = (sub: { name: string; sub_kind: number } | null | undefined) => siteSubLabelIn(site, sub)

  const toSub = scrapSubs.find((sub) => String(sub.id) === toId)
  const companyId = picks[0]?.companyId ?? 0
  const total = sumScrapLines(lines)
  const hasValueColumn = showValue && lines.some((line) => computeScrapLineValue(line) !== null)
  const showTotalValue = showValue && total.value !== null
  const noteMissing = !note.trim()

  const changeQty = (key: string, qty: number) => {
    setLines((current) => current.map((line) => (line.key === key ? { ...line, qty } : line)))
    setLineErrors((current) => dropKey(current, key))
  }
  const removeLine = (key: string) => {
    setLines((current) => current.filter((line) => line.key !== key))
    setLineErrors((current) => dropKey(current, key))
  }

  const submit = async () => {
    if (sending.current) return
    setTried(true)
    const invalid = lines.some((line) => describeScrapQtyError(line, formatQuantity))
    if (!toSub || lines.length === 0 || invalid || noteMissing) return
    sending.current = true
    setErrors([])
    setLineErrors({})
    const sent = lines
    try {
      const doc = await create.mutateAsync(
        buildScrapPayload({ companyId, fromSubId: fromSub.id, toSubId: toSub.id, docDate, note, lines: sent }),
      )
      toast.success(`Đã lập phiếu chuyển hủy nháp ${doc.doc_no || doc.code}`)
      onCreated()
      onClose()
      navigate(appRoutes.inventory.stockDocDetail(doc.id))
    } catch (error) {
      const blocked = readBlockedResult(error)
      if (blocked?.errors.length) {
        const byLine: Record<string, string> = {}
        const general: string[] = []
        for (const issue of blocked.errors) {
          const line = issue.line_no ? sent[issue.line_no - 1] : undefined
          if (line) byLine[line.key] = byLine[line.key] ? `${byLine[line.key]} ${issue.message}` : issue.message
          else general.push(issue.message)
        }
        setLineErrors(byLine)
        setErrors(general)
      } else {
        setErrors([extractErrorMessage(error)])
      }
    } finally {
      sending.current = false
    }
  }

  //  Không có `<form>` nên Enter vốn không gửi gì; chặn thêm để ô số trong bảng không kích nút nào đang được chọn.
  const blockEnter = (event: KeyboardEvent<HTMLDivElement>) => {
    if (event.key === 'Enter' && event.target instanceof HTMLInputElement) event.preventDefault()
  }

  return (
    <div className="space-y-4" onKeyDown={blockEnter}>
      <DialogHeader>
        <DialogTitle>Lập phiếu chuyển hủy</DialogTitle>
        <DialogDescription>
          Phiếu nháp. Hàng chỉ đổi chỗ khi thủ kho {site.name} xác nhận. Công ty: {companyName || 'chưa rõ'}.
        </DialogDescription>
      </DialogHeader>
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="space-y-1.5">
          <Label>Ngăn đi</Label>
          <ReadOnlyValue>{subLabel(fromSub)}</ReadOnlyValue>
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="scrap-to">Ngăn đến</Label>
          {scrapSubs.length > 1 ? (
            <Select value={toId} onValueChange={setToId}>
              <SelectTrigger id="scrap-to" className="w-full">
                <SelectValue placeholder="Chọn ngăn Chờ hủy" />
              </SelectTrigger>
              <SelectContent>
                {scrapSubs.map((sub) => (
                  <SelectItem key={sub.id} value={String(sub.id)}>
                    {subLabel(sub)}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          ) : (
            <ReadOnlyValue>{toSub ? subLabel(toSub) : `${site.name} chưa bật ngăn Chờ hủy`}</ReadOnlyValue>
          )}
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="scrap-date">Ngày phiếu</Label>
          <DatePicker id="scrap-date" value={docDate} onChange={setDocDate} clearable={false} />
        </div>
      </div>

      <div className="max-h-[45vh] overflow-auto rounded-md border">
        <table className="w-full min-w-[640px] text-sm">
          <thead className="sticky top-0 bg-muted text-xs text-muted-foreground">
            <tr>
              <th className="px-2 py-1.5 text-left font-medium">Mã</th>
              <th className="px-2 py-1.5 text-left font-medium">Tên</th>
              <th className="px-2 py-1.5 text-left font-medium">Thương hiệu</th>
              <th className="px-2 py-1.5 text-right font-medium">Tồn hiện tại</th>
              <th className="w-36 px-2 py-1.5 text-right font-medium">Số chuyển hủy</th>
              <th className="px-2 py-1.5 text-left font-medium">ĐVT</th>
              {hasValueColumn && <th className="px-2 py-1.5 text-right font-medium">Giá trị</th>}
              <th className="w-10 px-2 py-1.5">
                <span className="sr-only">Bỏ dòng</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {lines.map((line) => {
              const { row } = line
              const qtyError = describeScrapQtyError(line, formatQuantity) || lineErrors[line.key] || ''
              const isFull = line.qty > 0 && line.qty === Number(row.qty)
              const lineValue = computeScrapLineValue(line)
              return (
                <tr key={line.key} className="border-t align-top">
                  <td className="px-2 py-1.5 whitespace-nowrap">
                    {row.product_code}
                    {row.lot_code && <div className="text-xs text-muted-foreground">Lô {row.lot_code}</div>}
                  </td>
                  <td className="px-2 py-1.5">{row.product_name}</td>
                  <td className="px-2 py-1.5">{formatBrandName(row.brand_name)}</td>
                  <td className="px-2 py-1.5 text-right tabular-nums">{formatQuantity(row.qty)}</td>
                  <td className="px-2 py-1.5">
                    <NumberInput
                      value={line.qty}
                      onChange={(qty) => changeQty(line.key, qty)}
                      aria-label={`Số chuyển hủy ${row.product_code}`}
                      className={cn('h-8 text-right', qtyError && 'border-destructive')}
                    />
                    {qtyError && <p className="mt-0.5 text-xs text-destructive">{qtyError}</p>}
                    {isFull && (
                      <Badge
                        variant="outline"
                        className="mt-1 border-amber-300 bg-amber-50 font-normal text-amber-800 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200"
                      >
                        Hủy hết tồn của dòng
                      </Badge>
                    )}
                  </td>
                  <td className="px-2 py-1.5">{row.unit_name}</td>
                  {hasValueColumn && (
                    <td className="px-2 py-1.5 text-right tabular-nums">
                      {lineValue !== null && line.qty > 0 ? formatMoney(lineValue) : ''}
                    </td>
                  )}
                  <td className="px-2 py-1.5 text-right">
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      className="size-7"
                      aria-label={`Bỏ dòng ${row.product_code}`}
                      title="Bỏ dòng"
                      onClick={() => removeLine(line.key)}
                    >
                      <X className="size-4" />
                    </Button>
                  </td>
                </tr>
              )
            })}
            {lines.length === 0 && (
              <tr>
                <td colSpan={8} className="px-2 py-4 text-center text-muted-foreground">
                  Đã bỏ hết dòng. Đóng hộp rồi chọn lại dòng cần chuyển hủy.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <p className="flex flex-wrap items-baseline gap-x-3 rounded-md border bg-muted/40 px-3 py-2 text-sm" aria-live="polite">
        <b>
          Tổng: {formatQuantity(total.qty)}
          {total.unit ? ` ${total.unit}` : ' (nhiều đơn vị tính)'}
          {showTotalValue && `, giá trị ${formatMoney(total.value)} đ`}
        </b>
      </p>

      <div className="space-y-1.5">
        <Label htmlFor="scrap-note">
          Lý do
          <RequiredMark hint="Bắt buộc" />
        </Label>
        <Textarea
          id="scrap-note"
          rows={2}
          maxLength={NOTE_MAX}
          value={note}
          aria-invalid={tried && noteMissing}
          onChange={(event) => setNote(event.target.value)}
          placeholder="Ví dụ: chai móp khi bốc xếp, phát hiện lúc kiểm đầu ca"
        />
        {tried && noteMissing && <p className="text-xs text-destructive">Ghi lý do chuyển hủy.</p>}
      </div>

      <p className="rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm dark:border-amber-800 dark:bg-amber-950">
        Hàng đã vào ngăn Chờ hủy chỉ ra bằng phiếu xuất hủy kèm biên bản. Lỡ tay thì báo quản lý kho hủy phiếu.
      </p>

      {errors.length > 0 && (
        <ul className="space-y-1 text-sm text-destructive" role="alert">
          {errors.map((message) => (
            <li key={message}>{message}</li>
          ))}
        </ul>
      )}

      <DialogFooter className="gap-2">
        <Button type="button" variant="outline" onClick={onClose}>
          Đóng
        </Button>
        <Button type="button" onClick={() => void submit()} disabled={create.isPending || lines.length === 0 || !toSub}>
          Lập phiếu
        </Button>
      </DialogFooter>
    </div>
  )
}
