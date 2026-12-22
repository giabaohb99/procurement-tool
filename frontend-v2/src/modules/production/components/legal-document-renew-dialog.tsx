import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { cn } from '@/shared/utils/cn'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalDocument } from '../types/legal'
import { renewalForm, toCreateBody, validateDocumentForm, type DocumentForm } from '../utils/legal-document-form'
import { LEGAL_DIALOG_CONTENT, LEGAL_DIALOG_FOOTER, LEGAL_DIALOG_HEADER } from './legal-dialog-style'
import { LegalDocumentFields } from './legal-document-fields'

/**
 * Hộp *Gia hạn* một giấy (phase 03 mục 3.6, rà cổng 2 điểm 4): HAI BƯỚC. Bước 1 nhập giấy mới (loại theo giấy cũ, không đổi được) rồi lưu =
 * `POST .../documents` kèm `replaces_id`, giấy cũ thành *Ngưng* trong CÙNG giao dịch (câu xác nhận nằm ngay trong hộp). Bước 2 tải bản quét của
 * giấy MỚI. Đóng hộp ở bước 2 thì giấy mới vẫn đã lưu; dòng giấy chưa có bản quét có nút *Bản quét* để tải sau.
 * Lỗi máy chủ (giấy cũ đã bị gia hạn / ngưng trước đó) hiện nguyên văn và hộp ở lại bước 1.
 */
export function LegalDocumentRenewDialog({ old, onClose }: { old: LegalDocument; onClose: () => void }) {
  const once = useSingleFlight()
  const { can } = usePermission()
  const { createDocument } = useLegalMutations()
  const [form, setForm] = useState<DocumentForm>(() => renewalForm(old))
  const [created, setCreated] = useState<LegalDocument | null>(null)
  const oldLabel = `${old.doc_type_label}${old.doc_no ? ` ${old.doc_no}` : ''}`

  const submit = () =>
    once(async () => {
      const problem = validateDocumentForm(form, { renewing: true })
      if (problem) return void toast.error(problem)
      try {
        const next = await createDocument.mutateAsync({ recordId: old.legal_record_id, body: toCreateBody(form, old.id) })
        toast.success('Đã gia hạn: giấy mới đã lưu, giấy cũ đã ngưng')
        setCreated(next)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className={LEGAL_DIALOG_CONTENT}>
        {created ? (
          <>
            <DialogHeader className={LEGAL_DIALOG_HEADER}>
              <DialogTitle>Bản quét của giấy mới</DialogTitle>
              <DialogDescription>Giấy {created.doc_type_label}{created.doc_no ? ` ${created.doc_no}` : ''} đã lưu. Tải bản quét ngay hoặc để sau ở nút Bản quét trên dòng giấy.</DialogDescription>
            </DialogHeader>
            <DocumentAttachmentsCard entity="legal_document" entityId={created.id} canManage={can('legal_name', 'write')} />
            <DialogFooter className={LEGAL_DIALOG_FOOTER}>
              <Button type="button" onClick={onClose}>Xong</Button>
            </DialogFooter>
          </>
        ) : (
          <>
            <DialogHeader className={LEGAL_DIALOG_HEADER}>
              <DialogTitle>Gia hạn giấy</DialogTitle>
              <DialogDescription>Giấy cũ: {oldLabel}</DialogDescription>
            </DialogHeader>
            <LegalDocumentFields form={form} onChange={(patch) => setForm((f) => ({ ...f, ...patch }))} lockType idPrefix="legal-renew" supplierLabel={old.supplier_name || (form.supplier_id ? `#${form.supplier_id}` : '')} />
            <p className="rounded-md bg-amber-500/10 px-3 py-2 text-sm text-amber-800 dark:text-amber-200">
              Lưu là giấy cũ ({oldLabel}) chuyển sang <strong>Ngưng</strong> ngay, cùng lúc với giấy mới được tạo. Bản quét của giấy cũ vẫn giữ ở giấy cũ.
            </p>
            {/*  Nhãn nút lưu dài gấp ba *Hủy* nên hộp này để mỗi nút vừa chữ của nó, không ép bằng nhau. */}
            <DialogFooter className={cn(LEGAL_DIALOG_FOOTER, '[&>button]:min-w-0')}>
              <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
              <Button type="button" disabled={createDocument.isPending} onClick={() => void submit()}>Lưu giấy mới, ngưng giấy cũ</Button>
            </DialogFooter>
          </>
        )}
      </DialogContent>
    </Dialog>
  )
}
