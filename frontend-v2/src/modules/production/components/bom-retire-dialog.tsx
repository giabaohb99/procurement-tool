import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { BOM_RETIRE_REASON_MAX } from '../utils/bom-actions'

/** Hộp hỏi lý do khi cho một bản hết hiệu lực (lý do bắt buộc, tối đa 200 ký tự). */
export function BomRetireDialog({
  open,
  onOpenChange,
  pending,
  onConfirm,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  pending: boolean
  onConfirm: (reason: string) => void
}) {
  return (
    <ReasonConfirmDialog
      open={open}
      onOpenChange={onOpenChange}
      title="Cho bản hết hiệu lực"
      description="Lý do được ghép vào đầu ghi chú của bản; ghi chú cũ quá dài sẽ bị cắt ở 500 ký tự. Bản đang mặc định thì bộ này không còn bản mặc định."
      label="Lý do (bắt buộc)"
      confirmText="Hết hiệu lực"
      destructive
      maxLength={BOM_RETIRE_REASON_MAX}
      pending={pending}
      onConfirm={onConfirm}
    />
  )
}
