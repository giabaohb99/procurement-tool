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
 * Vùng nút của chi tiết hợp đồng cho phòng Sản xuất (bao-CR-818, phase-02 mục 2).
 *
 * Ba nút đi đường hẹp `PATCH /api/contracts/{cid}/processing-flags` (quyền `supplier_license.write`), dùng được cả với
 * hợp đồng Thu mua tạo mà phòng không sửa được bằng biểu mẫu. Đường đó chỉ nhận bốn trường, nên các nút không bao giờ
 * đụng ô nào khác của hợp đồng.
 */
export function ContractProcessingActions({ contract }: { contract: Contract }) {
  const { can } = usePermission()
  const flags = useContractFlags(contract.id)
  const [dialog, setDialog] = useState<'renewing' | 'renew' | null>(null)

  if (!can('supplier_license', 'write')) return null

  const isProcessing = Boolean(contract.is_processing)
  return (
    <>
      <Button
        type="button"
        variant="outline"
        size="sm"
        disabled={flags.isPending}
        onClick={() => flags.mutate({ is_processing: !isProcessing })}
      >
        <Factory />
        {isProcessing ? 'Bỏ đánh dấu hợp đồng gia công' : 'Đánh dấu hợp đồng gia công'}
      </Button>

      {isProcessing && contract.end_date && (
        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={flags.isPending}
          onClick={() => (contract.is_renewing ? flags.mutate({ is_renewing: false }) : setDialog('renewing'))}
        >
          <Hourglass />
          {contract.is_renewing ? 'Bỏ đánh dấu đang gia hạn' : 'Đánh dấu đang gia hạn'}
        </Button>
      )}

      {isProcessing && (
        <Button type="button" variant="outline" size="sm" onClick={() => setDialog('renew')}>
          <CalendarClock />
          Gia hạn hợp đồng
        </Button>
      )}

      {dialog === 'renewing' && (
        <MarkRenewingDialog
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

/** Hộp *Đánh dấu đang gia hạn*: chỉ một ô ghi chú (cũng dùng cho giấy phép). */
export function MarkRenewingDialog({
  pending,
  onClose,
  onSave,
}: {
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
          <DialogDescription>
            Giấy đã quá hạn mà đang làm thủ tục gia hạn thì hiện nhãn vàng "Hết hạn, đang gia hạn" thay cho nhãn đỏ.
          </DialogDescription>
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
