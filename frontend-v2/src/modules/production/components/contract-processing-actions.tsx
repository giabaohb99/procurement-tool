import { CalendarClock, Factory, Hourglass } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { formatDate } from '@/shared/utils/format-date'
import { useContractFlags } from '../hooks/use-processor-docs'
import type { Contract } from '../types/contract'

const NOTE_MAX = 255

/**
 * Vùng nút của chi tiết hợp đồng cho phòng Sản xuất (bao-CR-818, phase-02 mục 2), nằm trong thẻ *Thời hạn* (duoc-CR-870).
 *
 * Ba nút đi đường hẹp `PATCH /api/contracts/{cid}/processing-flags` (quyền `supplier_license.write`), dùng được cả với
 * hợp đồng Thu mua tạo mà phòng không sửa được bằng biểu mẫu. Đường đó chỉ nhận bốn trường, nên các nút không bao giờ
 * đụng ô nào khác của hợp đồng.
 *
 * `formDirty` (rà cụm 2, G6): bấm nút làm chi tiết nạp lại và biểu mẫu `reset`, sửa dở trên biểu mẫu sẽ mất mà không hỏi; nên
 * tắt cả ba nút tới khi người dùng lưu hoặc bỏ sửa.
 */
export function ContractProcessingActions({
  contract,
  formDirty = false,
  withoutForm = false,
}: {
  contract: Contract
  formDirty?: boolean
  /** Đứng ở khung chi tiết không có biểu mẫu (màn Hạn giấy tờ): người sửa được hợp đồng cũng cần nút *Đánh dấu đang gia hạn*. */
  withoutForm?: boolean
}) {
  const { can } = usePermission()
  const flags = useContractFlags(contract.id)
  const [dialog, setDialog] = useState<'renewing' | 'renew' | null>(null)

  if (!can('supplier_license', 'write')) return null

  const isProcessing = Boolean(contract.is_processing)
  //  Sửa được biểu mẫu thì hai cờ đã có công tắc ở đó; nút đánh dấu chỉ dành cho người không sửa được hợp đồng (duoc-CR-870).
  const hasFormSwitches = can('contract', 'write') && contract.can_edit !== false
  const busy = flags.isPending || formDirty
  const hint = formDirty ? 'Lưu hoặc bỏ phần đang sửa trên biểu mẫu trước' : undefined
  return (
    <>
      {isProcessing && (
        <Button type="button" variant="outline" size="sm" disabled={busy} title={hint} onClick={() => setDialog('renew')}>
          <CalendarClock />
          Gia hạn hợp đồng
        </Button>
      )}

      {(withoutForm || !hasFormSwitches) && isProcessing && contract.end_date && (
        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={busy}
          title={hint}
          onClick={() => (contract.is_renewing ? flags.mutate({ is_renewing: false }) : setDialog('renewing'))}
        >
          <Hourglass />
          {contract.is_renewing ? 'Bỏ đánh dấu đang gia hạn' : 'Đánh dấu đang gia hạn'}
        </Button>
      )}

      {!hasFormSwitches && (
        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={busy}
          title={hint}
          onClick={() => flags.mutate({ is_processing: !isProcessing })}
        >
          <Factory />
          {isProcessing ? 'Bỏ đánh dấu hợp đồng gia công' : 'Đánh dấu hợp đồng gia công'}
        </Button>
      )}

      {dialog === 'renewing' && (
        <MarkRenewingDialog
          description={'Hợp đồng đã quá hạn mà đang làm thủ tục gia hạn thì hiện nhãn vàng "Hết hạn, đang gia hạn" thay cho nhãn đỏ.'}
          pending={flags.isPending}
          onClose={() => setDialog(null)}
          onSave={(note) =>
            flags.mutate({ is_renewing: true, renewal_note: note }, { onSuccess: () => setDialog(null) })
          }
        />
      )}
      {dialog === 'renew' && (
        <RenewContractDialog
          oldEndDate={contract.end_date}
          pending={flags.isPending}
          onClose={() => setDialog(null)}
          onSave={(endDate, note) =>
            flags.mutate({ end_date: endDate, renewal_note: note }, { onSuccess: () => setDialog(null) })
          }
        />
      )}
    </>
  )
}

const LICENSE_RENEWING_TEXT =
  'Giấy đã quá hạn mà đang làm thủ tục gia hạn thì hiện nhãn vàng "Hết hạn, đang gia hạn" thay cho nhãn đỏ.'

/** Hộp *Đánh dấu đang gia hạn*: chỉ một ô ghi chú; dùng chung cho giấy phép (câu mặc định) và hợp đồng (truyền câu riêng, G7). */
export function MarkRenewingDialog({
  description = LICENSE_RENEWING_TEXT,
  pending,
  onClose,
  onSave,
}: {
  description?: string
  pending: boolean
  onClose: () => void
  onSave: (note: string) => void
}) {
  const [note, setNote] = useState('')
  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Đánh dấu đang gia hạn</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        <div className="space-y-1.5">
          <Label htmlFor="renewing-note">Ghi chú gia hạn</Label>
          <Textarea
            id="renewing-note"
            value={note}
            maxLength={NOTE_MAX}
            placeholder="VD: đã nộp hồ sơ ngày 05/12, chờ bản mới"
            onChange={(e) => setNote(e.target.value)}
          />
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>
            Hủy
          </Button>
          <Button type="button" disabled={pending} onClick={() => onSave(note.trim())}>
            Lưu
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

/** Hộp *Gia hạn hợp đồng*: ngày hết hạn mới (bắt buộc) và ghi chú; chỉ gửi hai trường đó. */
export function RenewContractDialog({
  oldEndDate,
  pending,
  onClose,
  onSave,
}: {
  oldEndDate: string
  pending: boolean
  onClose: () => void
  onSave: (endDate: string, note: string) => void
}) {
  const [endDate, setEndDate] = useState('')
  const [note, setNote] = useState('')
  const [error, setError] = useState('')
  const submit = () => {
    if (!endDate) {
      setError('Chọn ngày hết hạn mới')
      return
    }
    //  Rà cụm 3 vòng 2, R1: máy chủ giữ cờ đang gia hạn khi ngày không đổi, nên chặn ở đây cho câu "nhãn tự bỏ" luôn đúng.
    if (endDate === oldEndDate) {
      setError('Ngày mới trùng ngày hết hạn hiện tại')
      return
    }
    onSave(endDate, note.trim())
  }
  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Gia hạn hợp đồng</DialogTitle>
          <DialogDescription>
            {oldEndDate
              ? `Ngày hết hạn hiện tại: ${formatDate(oldEndDate)}. Lưu xong nhãn đang gia hạn tự bỏ.`
              : 'Hợp đồng chưa có ngày hết hạn. Lưu xong hệ thống nhắc hạn theo ngày mới.'}
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-3">
          <div className="space-y-1.5">
            <Label htmlFor="renew-end-date">
              Ngày hết hạn mới <span className="text-destructive">*</span>
            </Label>
            <DatePicker
              id="renew-end-date"
              value={endDate}
              onChange={(v) => {
                setEndDate(v)
                setError('')
              }}
            />
            {error && <p className="text-xs text-destructive">{error}</p>}
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="renew-note">Ghi chú</Label>
            <Textarea id="renew-note" value={note} maxLength={NOTE_MAX} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>
            Hủy
          </Button>
          <Button type="button" disabled={pending} onClick={submit}>
            Lưu ngày mới
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
