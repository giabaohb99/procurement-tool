import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalDocument, LegalRecord } from '../types/legal'
import { emptyDocumentForm, formFromDocument, toCreateBody, validateDocumentForm, type DocumentForm } from '../utils/legal-document-form'
import { buildDocumentPatch } from '../utils/legal-document-patch'
import { LegalDocumentFields } from './legal-document-fields'

interface LegalDocumentFormDialogProps {
  record: LegalRecord
  /** Có `document` là SỬA giấy đó; không có là THÊM giấy vào hồ sơ. */
  document?: LegalDocument
  /** Thêm xong: gọi để cha mở ngay ngăn *Bản quét* của giấy mới. */
  onCreated?: (document: LegalDocument) => void
  onClose: () => void
}

/**
 * Hộp *Thêm giấy* / *Sửa giấy* (phase 03 mục 3.6). Kiểm trước khi gửi (ngày hết hạn không trước ngày bắt đầu, dải năm, độ dài); lỗi
 * của máy chủ hiện NGUYÊN VĂN. Sửa dùng `buildDocumentPatch`: chỉ ô đổi, xóa ngày và bật *Vô hạn* gửi `null` tường minh.
 * Kiểm pháp lý chỉ CẢNH BÁO, không chặn lưu giấy.
 */
export function LegalDocumentFormDialog({ record, document, onCreated, onClose }: LegalDocumentFormDialogProps) {
  const once = useSingleFlight()
  const { createDocument, updateDocument } = useLegalMutations()
  const [form, setForm] = useState<DocumentForm>(() => (document ? formFromDocument(document) : emptyDocumentForm()))
  const patchForm = (patch: Partial<DocumentForm>) => setForm((f) => ({ ...f, ...patch }))

  const submit = () =>
    once(async () => {
      const problem = validateDocumentForm(form)
      if (problem) return void toast.error(problem)
      try {
        if (document) {
          const patch = buildDocumentPatch(document, form)
          if (Object.keys(patch).length > 0) await updateDocument.mutateAsync({ id: document.id, body: patch })
          toast.success('Đã cập nhật giấy')
          return onClose()
        }
        const created = await createDocument.mutateAsync({ recordId: record.id, body: toCreateBody(form) })
        toast.success('Đã thêm giấy')
        onClose()
        onCreated?.(created)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>{document ? 'Sửa giấy' : 'Thêm giấy'} · hồ sơ số {record.record_no}</DialogTitle>
          <DialogDescription>Bản quét của giấy tải ở nút Bản quét sau khi lưu.</DialogDescription>
        </DialogHeader>
        <LegalDocumentFields form={form} onChange={patchForm} supplierLabel={document?.supplier_name || (form.supplier_id ? `#${form.supplier_id}` : '')} />
        <DialogFooter className="sticky bottom-0 bg-background pt-2 pr-16 sm:pr-20">
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={createDocument.isPending || updateDocument.isPending} onClick={() => void submit()}>
            {document ? 'Lưu' : 'Thêm giấy'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
