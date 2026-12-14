import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'

/**
 * Hộp lỗi duyệt lô: hiện NGUYÊN chuỗi lỗi của backend (các câu nối bằng `; `, có thể kèm *(và N lỗi nữa)*). Chỉ xuống dòng sau
 * mỗi `; ` cho dễ đọc; không tách ý, không bắt id. Không cặp nào được duyệt và tick vẫn giữ để người dùng gỡ dòng sai rồi duyệt lại.
 */
export function SupplierCodeApproveErrorDialog({ message, onClose }: { message: string | null; onClose: () => void }) {
  return (
    <Dialog open={message !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Chưa duyệt được</DialogTitle>
          <DialogDescription>Không cặp nào được duyệt. Các dòng đã chọn vẫn giữ nguyên, gỡ dòng sai rồi duyệt lại.</DialogDescription>
        </DialogHeader>
        <p className="max-h-[50dvh] overflow-y-auto whitespace-pre-line break-words text-sm">{message?.replaceAll('; ', ';\n')}</p>
        <DialogFooter>
          <Button type="button" onClick={onClose}>Đóng</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
