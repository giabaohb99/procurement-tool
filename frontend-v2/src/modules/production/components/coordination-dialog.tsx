import { Loader2 } from 'lucide-react'
import type { ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { cn } from '@/shared/utils/cn'

interface CoordinationDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  title: string
  description?: ReactNode
  /** Đã gõ dở: bấm Hủy / X thì hỏi lại trước khi bỏ nội dung — sổ `/ui` C-01. */
  dirty?: boolean
  pending?: boolean
  confirmText: string
  confirmDisabled?: boolean
  destructive?: boolean
  onConfirm: () => void
  /** Nút phụ đứng trước nút xác nhận (vd *Lưu nháp* cạnh *Chốt phiếu*). Nhớ `type="button"`. */
  footerExtra?: ReactNode
  className?: string
  children: ReactNode
}

/**
 * Hộp thao tác nhanh của chuỗi điều phối (sửa dòng, lập phiếu chuyển, ghi báo có hàng…). Theo sổ `/ui` C-01: chỉ đóng bằng
 * Hủy / X — bấm nền ngoài và Esc không đóng; đã gõ dở thì Hủy / X hỏi lại trước khi bỏ. Đang gửi thì không đóng. Nút xác nhận
 * `type="button"` để Enter trong ô không gửi nhầm form cha (bốn bẫy biểu mẫu).
 */
export function CoordinationDialog({
  open,
  onOpenChange,
  title,
  description,
  dirty = false,
  pending = false,
  confirmText,
  confirmDisabled = false,
  destructive = false,
  onConfirm,
  footerExtra,
  className,
  children,
}: CoordinationDialogProps) {
  const requestClose = async () => {
    if (pending) return
    if (dirty && !(await confirm({ message: 'Bạn đã nhập dở. Đóng và bỏ nội dung này?' }))) return
    onOpenChange(false)
  }

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        if (next) onOpenChange(true)
        else void requestClose()
      }}
    >
      <DialogContent
        className={cn('max-h-[90vh] overflow-y-auto sm:max-w-lg', className)}
        onInteractOutside={(e) => e.preventDefault()}
        onEscapeKeyDown={(e) => e.preventDefault()}
      >
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          {description ? <DialogDescription>{description}</DialogDescription> : null}
        </DialogHeader>
        <div className="space-y-4">{children}</div>
        <DialogFooter>
          <Button type="button" variant="outline" disabled={pending} onClick={() => void requestClose()}>
            Hủy
          </Button>
          {footerExtra}
          <Button
            type="button"
            variant={destructive ? 'destructive' : 'default'}
            disabled={pending || confirmDisabled}
            onClick={onConfirm}
          >
            {pending && <Loader2 className="animate-spin" />}
            {confirmText}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
