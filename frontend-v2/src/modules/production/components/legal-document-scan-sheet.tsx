import { usePermission } from '@/core/authorization/use-permission'
import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/shared/ui/sheet'

/**
 * Ngăn *Bản quét* của MỘT giấy pháp lý (phase 03 mục 3.6, khuôn `license-detail-sheet.tsx`). Tệp thuộc loại đối tượng riêng tư
 * `legal_document`: máy chủ KHÔNG trả `url` đọc thẳng kho, mọi lượt xem và tải đi qua `/api/attachments/{id}/view` và `/download` có kiểm quyền.
 * Tải lên và xóa tệp cần `legal_name.write`; xem chỉ cần `legal_name.read` (người vào được màn này).
 */
export function LegalDocumentScanSheet({ documentId, title, onClose }: { documentId: number; title: string; onClose: () => void }) {
  const { can } = usePermission()
  return (
    <Sheet open onOpenChange={(open) => !open && onClose()}>
      <SheetContent side="right" className="w-full overflow-y-auto sm:max-w-xl">
        <SheetHeader>
          <SheetTitle>Bản quét giấy</SheetTitle>
          <SheetDescription>{title}</SheetDescription>
        </SheetHeader>
        <div className="px-4 pb-4">
          <DocumentAttachmentsCard entity="legal_document" entityId={documentId} canManage={can('legal_name', 'write')} />
        </div>
      </SheetContent>
    </Sheet>
  )
}
