import { Loader2 } from 'lucide-react'
import { useId, useState, type ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'

interface ReasonDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  title: string
  description?: ReactNode
  label?: string
  confirmText: string
  cancelText?: string
  destructive?: boolean
  /** Lý do không bắt buộc (ví dụ Đóng đơn khi đã nhận đủ). */
  optional?: boolean
  maxLength?: number
  pending?: boolean
  /** Lỗi máy chủ trả ở ô lý do (400 theo ô `reason`), hiện ngay dưới ô. */
  error?: string
  /** Phần thêm phía trên ô lý do: ô chọn trạng thái, danh sách dòng... */
  children?: ReactNode
  /** Nút phụ đứng đầu hàng nút, ví dụ *Trả về tự động* của Đổi trạng thái. */
  extraAction?: ReactNode
  onConfirm: (reason: string) => void
}

/**
 * Hộp hỏi lý do của Đơn hàng sản xuất (plan điều 37): nút xác nhận luôn bấm được; lý do trống hay toàn khoảng trắng thì
 * báo *Cần ghi lý do* ngay tại ô, lỗi máy chủ ở ô lý do cũng hiện tại đó. Hộp chung `ReasonConfirmDialog` chỉ khóa nút
 * nên người dùng không biết vì sao không bấm được.
 */
export function ReasonDialog(props: ReasonDialogProps) {
  const { open, onOpenChange, title, description } = props
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          {description && <DialogDescription>{description}</DialogDescription>}
        </DialogHeader>
        {/*  Thân tách riêng để chữ đã gõ tự mất khi hộp đóng (đóng là rời cây, mở lại dựng mới). */}
        {open && <ReasonBody {...props} />}
      </DialogContent>
    </Dialog>
  )
}

function ReasonBody({
  onOpenChange,
  label = 'Lý do',
  confirmText,
  cancelText = 'Đóng',
  destructive = false,
  optional = false,
  maxLength = 500,
  pending = false,
  error,
  children,
  extraAction,
  onConfirm,
}: ReasonDialogProps) {
  const fieldId = useId()
  const [reason, setReason] = useState('')
  const [touched, setTouched] = useState(false)
  const missing = !optional && reason.trim() === ''
  const shownError = (touched && missing ? 'Cần ghi lý do' : '') || error || ''

  const submit = () => {
    setTouched(true)
    if (missing || pending) return
    onConfirm(reason.trim())
  }

  return (
    <>
      {children}
      <div className="space-y-2">
        <Label htmlFor={fieldId}>
          {label} {!optional && <span className="text-destructive">*</span>}
        </Label>
        <Textarea
          id={fieldId}
          autoFocus={!children}
          rows={3}
          maxLength={maxLength}
          value={reason}
          aria-invalid={Boolean(shownError)}
          className={cn(shownError && 'border-destructive')}
          onChange={(event) => setReason(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && (event.metaKey || event.ctrlKey)) {
              event.preventDefault()
              submit()
            }
          }}
        />
        {shownError && <p className="text-xs text-destructive">{shownError}</p>}
      </div>
      <DialogFooter>
        {extraAction && <div className="mr-auto">{extraAction}</div>}
        <Button type="button" variant="outline" disabled={pending} onClick={() => onOpenChange(false)}>
          {cancelText}
        </Button>
        <Button type="button" variant={destructive ? 'destructive' : 'default'} disabled={pending} onClick={submit}>
          {pending && <Loader2 className="size-4 animate-spin" />}
          {confirmText}
        </Button>
      </DialogFooter>
    </>
  )
}
