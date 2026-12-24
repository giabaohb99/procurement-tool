import { CircleAlert, Info, Lightbulb, Loader2 } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { labelOf, STOCK_REPORT_GROUP } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { Textarea } from '@/shared/ui/textarea'
import { useUpdateReason } from '../hooks/use-stock-catalog'
import type { StockReason, StockReasonPatch } from '../types/stock-doc'
import {
  BIN_OPTIONS,
  canHaveFromBin,
  canHaveToBin,
  fromBinLabel,
  REASON_DESCRIPTION_MAX,
  REASON_NAME_MAX,
  reasonBinErrors,
  reasonExample,
  reasonTextErrors,
  toBinLabel,
} from '../utils/stock-reason-bins'

const EMPTY = 'none'

interface StockReasonDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  reason: StockReason
  /** `warehouse.write`: mới sửa được ngăn, tên, mô tả và ngừng dùng. */
  canEdit: boolean
}

function yesNo(value: boolean | undefined): string {
  return value ? 'Có' : 'Không'
}

/**
 * Chi tiết một loại nhập xuất (luật D16: bấm dòng mở chi tiết, sửa trong chi tiết; popup dòng phải đủ cột). Người có
 * `warehouse.write` sửa ngăn đi / ngăn đến, tên, mô tả và bấm Ngừng dùng / Dùng lại (không xóa thật); mã, loại phiếu và các cờ
 * chỉ xem. Loại hệ thống (`bins_locked`) chỉ xem hết, trừ công tắc *Hỏi khoản mục chi phí* trong phần Thông tin kỹ thuật (mã không
 * gọi cờ này; demo dev 21/12, A1 chốt). Câu ví dụ đổi theo ngăn đang chọn (A1 giao 21/12).
 */
export function StockReasonDialog({ open, onOpenChange, reason, canEdit }: StockReasonDialogProps) {
  const update = useUpdateReason()
  const [from, setFrom] = useState<number | null>(reason.from_sub_kind ?? null)
  const [to, setTo] = useState<number | null>(reason.to_sub_kind ?? null)
  const [name, setName] = useState(reason.name)
  const [description, setDescription] = useState(reason.description ?? '')
  const [costNote, setCostNote] = useState(!!reason.needs_cost_note)
  const [showErrors, setShowErrors] = useState(false)
  //  Bấm Đóng / Esc / bấm ra ngoài khi còn thay đổi chưa lưu: hỏi trước (Agent 3 soát dev 21/12, gợi ý e).
  const [confirmDiscard, setConfirmDiscard] = useState(false)
  const inFlight = useRef(false)
  //  Trạng thái lúc vừa bấm Ngừng dùng / Dùng lại xong: chặn cú bấm thứ hai lọt vào trước khi hộp nhận bản mới (bấm đúp).
  const toggledFrom = useRef<boolean | null>(null)
  const locked = !!reason.bins_locked
  const editable = canEdit && !locked
  const fromEditable = editable && canHaveFromBin(reason.doc_type)
  const toEditable = editable && canHaveToBin(reason.doc_type)
  const errors = [...reasonTextErrors(name, description), ...reasonBinErrors(reason.doc_type, from, to)]

  const patch: StockReasonPatch = {}
  if (from !== (reason.from_sub_kind ?? null)) patch.from_sub_kind = from
  if (to !== (reason.to_sub_kind ?? null)) patch.to_sub_kind = to
  if (name.trim() !== reason.name) patch.name = name.trim()
  if (description.trim() !== (reason.description ?? '')) patch.description = description.trim()
  if (costNote !== !!reason.needs_cost_note) patch.needs_cost_note = costNote
  const changed = Object.keys(patch).length > 0

  const requestOpenChange = (value: boolean) => {
    if (!value && changed && !confirmDiscard) {
      setConfirmDiscard(true)
      return
    }
    onOpenChange(value)
  }

  const send = async (payload: StockReasonPatch, message: string, close: boolean) => {
    if (inFlight.current) return
    inFlight.current = true
    try {
      await update.mutateAsync({ id: reason.id, ...payload })
      toast.success(message)
      if ('is_active' in payload) toggledFrom.current = reason.is_active
      if (close) onOpenChange(false)
    } catch {
      //  Lỗi đã có toast chung (vd tên trùng); hộp giữ nguyên để sửa lại.
    } finally {
      inFlight.current = false
    }
  }

  const save = () => {
    if (errors.length) {
      setShowErrors(true)
      return
    }
    void send(patch, 'Đã lưu loại nhập xuất', true)
  }

  const toggleActive = () => {
    if (toggledFrom.current === reason.is_active) return
    void send(
      { is_active: !reason.is_active },
      reason.is_active ? `Đã ngừng dùng loại ${reason.name}` : `Đã dùng lại loại ${reason.name}`,
      false,
    )
  }

  const binSelect = (
    id: string,
    value: number | null,
    onChange: (value: number | null) => void,
    emptyLabel: string,
  ) => (
    <Select value={value ? String(value) : EMPTY} onValueChange={(v) => onChange(v === EMPTY ? null : Number(v))}>
      <SelectTrigger id={id} className="w-full">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={EMPTY}>{emptyLabel}</SelectItem>
        {BIN_OPTIONS.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )

  //  Ô người dùng cần đọc đứng ngoài; cờ kỹ thuật (mã, nhóm báo cáo, nạp sẵn, thứ tự...) gom vào mục thu gọn bên dưới, vẫn đủ hết
  //  (luật popup đủ trường) mà không rối mắt người dùng thường (Agent 3 soát dev 21/12, gợi ý a). Thứ tự ô giống nhau giữa loại hệ
  //  thống và loại thường (gợi ý f).
  const mainFields: [string, string][] = [
    ['Loại phiếu', reason.doc_type_label ?? ''],
    ['Cần chứng từ gốc', yesNo(reason.needs_source)],
  ]
  const technicalFields: [string, string][] = [
    ['Mã', reason.code],
    ['Nhóm báo cáo', reason.report_group ? labelOf(STOCK_REPORT_GROUP, String(reason.report_group)) : ''],
    ['Tính vào hao hụt', yesNo(reason.is_loss)],
    ['Hàng vào tính giá 0', yesNo(reason.is_zero_cost)],
    ['Máy nạp sẵn', yesNo(reason.is_system)],
    ['Thứ tự trong ô chọn', reason.sort_order === undefined ? '' : String(reason.sort_order)],
  ]
  const fieldGrid = (rows: [string, string][]) => (
    <div className="grid gap-3 sm:grid-cols-2">
      {rows.map(([label, value]) => (
        <div key={label} className="space-y-1">
          <Label>{label}</Label>
          <ReadOnlyValue>{value}</ReadOnlyValue>
        </div>
      ))}
    </div>
  )

  return (
    <Dialog open={open} onOpenChange={requestOpenChange}>
      <DialogContent closeLabel="Đóng hộp" className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex flex-wrap items-center gap-2">
            {reason.name}
            {locked && <Badge variant="secondary">Loại hệ thống</Badge>}
            {reason.is_active ? (
              <Badge className={TONE_CLASS.done}>Đang dùng</Badge>
            ) : (
              <Badge className={TONE_CLASS.neutral}>Ngừng dùng</Badge>
            )}
          </DialogTitle>
          <DialogDescription>Loại nhập xuất, mã {reason.code}</DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          <div className="space-y-1">
            <Label htmlFor="reason-name">Tên</Label>
            {editable ? (
              <Input
                id="reason-name"
                value={name}
                maxLength={REASON_NAME_MAX}
                onChange={(event) => setName(event.target.value)}
              />
            ) : (
              <ReadOnlyValue>{reason.name}</ReadOnlyValue>
            )}
          </div>
          {fieldGrid(mainFields)}
          <div className="space-y-1">
            <Label htmlFor="reason-description">Mô tả</Label>
            {editable ? (
              <Textarea
                id="reason-description"
                rows={2}
                value={description}
                maxLength={REASON_DESCRIPTION_MAX}
                onChange={(event) => setDescription(event.target.value)}
              />
            ) : (
              <ReadOnlyValue multiline>{reason.description ?? ''}</ReadOnlyValue>
            )}
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div className="space-y-1">
              <Label htmlFor="reason-from-bin">Ngăn đi</Label>
              {fromEditable ? (
                binSelect('reason-from-bin', from, setFrom, 'Người lập chọn')
              ) : (
                <ReadOnlyValue>{fromBinLabel(reason)}</ReadOnlyValue>
              )}
            </div>
            <div className="space-y-1">
              <Label htmlFor="reason-to-bin">Ngăn đến</Label>
              {toEditable ? (
                binSelect('reason-to-bin', to, setTo, 'Kho đến người lập chọn')
              ) : (
                <ReadOnlyValue>{toBinLabel(reason)}</ReadOnlyValue>
              )}
            </div>
          </div>
          <p className="flex gap-2 rounded-md border bg-muted/40 p-3 text-sm" data-testid="reason-example">
            <Lightbulb className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
            {reasonExample(reason.doc_type, from, to)}
          </p>
          {locked ? (
            <p className="flex gap-2 text-sm text-muted-foreground">
              <Info className="mt-0.5 size-4 shrink-0" />
              Loại hệ thống, chỉ xem: không đổi ngăn, tên hay ngừng dùng ở đây; cần đổi thì báo quản trị hệ thống.
            </p>
          ) : (
            <p className="flex gap-2 text-sm text-muted-foreground">
              <Info className="mt-0.5 size-4 shrink-0" />
              Đổi ngăn chỉ áp cho lần lưu phiếu sau; phiếu đã lưu giữ nguyên ngăn cũ.
            </p>
          )}
          {editable && (
            <p className="flex gap-2 text-sm text-muted-foreground">
              <Info className="mt-0.5 size-4 shrink-0" />
              Ngừng dùng: loại này không hiện ở ô chọn khi lập phiếu và máy chặn phiếu mới dùng nó; phiếu đã lập giữ nguyên.
              Không xóa hẳn, bấm Dùng lại là dùng tiếp được.
            </p>
          )}
          <details className="rounded-md border px-3 py-2">
            <summary className="cursor-pointer text-sm text-muted-foreground">Thông tin kỹ thuật</summary>
            <div className="space-y-3 pt-3">
              {fieldGrid(technicalFields)}
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <Checkbox
                    id="reason-cost-note"
                    checked={costNote}
                    disabled={!canEdit}
                    onCheckedChange={(value) => setCostNote(value === true)}
                  />
                  <Label htmlFor="reason-cost-note">Hỏi khoản mục chi phí</Label>
                </div>
                <p className="text-xs text-muted-foreground">
                  Bật thì phiếu loại này có ô Khoản mục chi phí (hàng hao hụt, đưa vào chi phí: ghi khoản mục và bên chịu).
                </p>
              </div>
            </div>
          </details>
          {confirmDiscard && (
            <div role="status" className="flex flex-wrap items-center gap-2 rounded-md border border-warning/40 bg-warning/10 p-3 text-sm">
              <CircleAlert className="size-4 shrink-0 text-warning" />
              <span className="mr-auto">Còn thay đổi chưa lưu. Đóng thì bỏ các thay đổi này.</span>
              <Button type="button" size="sm" variant="outline" onClick={() => setConfirmDiscard(false)}>
                Ở lại sửa tiếp
              </Button>
              <Button type="button" size="sm" variant="destructive" onClick={() => onOpenChange(false)}>
                Bỏ thay đổi
              </Button>
            </div>
          )}
          {showErrors && errors.length > 0 && (
            <ul
              role="alert"
              className="space-y-1.5 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {errors.map((text) => (
                <li key={text} className="flex gap-2">
                  <CircleAlert className="mt-0.5 size-4 shrink-0" />
                  <span>{text}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <DialogFooter className="gap-2">
          {editable && (
            <Button
              type="button"
              variant="outline"
              className="sm:mr-auto"
              disabled={update.isPending}
              onClick={toggleActive}
            >
              {reason.is_active ? 'Ngừng dùng' : 'Dùng lại'}
            </Button>
          )}
          <Button type="button" variant="outline" onClick={() => requestOpenChange(false)}>
            Đóng
          </Button>
          {canEdit && (
            <Button type="button" disabled={!changed || update.isPending} onClick={save}>
              {update.isPending && <Loader2 className="size-4 animate-spin" />}
              Lưu
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
