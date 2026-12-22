import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Label } from '@/shared/ui/label'
import { Switch } from '@/shared/ui/switch'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalDocument, LegalRecord } from '../types/legal'
import { LegalDocumentFormDialog } from './legal-document-form-dialog'
import { LegalDocumentRenewDialog } from './legal-document-renew-dialog'
import { LegalDocumentScanSheet } from './legal-document-scan-sheet'
import { LegalDocumentTable, type LegalDocumentActions } from './legal-document-table'

type DocDialog = { kind: 'add' } | { kind: 'edit' | 'renew' | 'scan'; doc: LegalDocument } | null

/**
 * Khối *Giấy tờ* của một hồ sơ (phase 03 mục 3.6): bảng giấy, công tắc *Hiện giấy đã ngưng* (mặc định ẩn), thêm / sửa / gia hạn / ngưng / xóa / bản quét.
 * Ngưng và xóa đều qua hộp xác nhận. Giấy vừa thêm tự mở ngăn *Bản quét*. Mọi nút ghi gác theo quyền `legal_name` (không có quyền thì không có nút).
 */
export function LegalRecordDocumentsSection({ record, highlightId }: { record: LegalRecord; highlightId?: number | null }) {
  const { can } = usePermission()
  const { updateDocument, removeDocument } = useLegalMutations()
  const [showInactive, setShowInactive] = useState(false)
  const [dialog, setDialog] = useState<DocDialog>(null)
  const canWrite = can('legal_name', 'write')
  const canCreate = can('legal_name', 'create')
  const canDelete = can('legal_name', 'delete')
  const label = (d: LegalDocument) => `${d.doc_type_label}${d.doc_no ? ` ${d.doc_no}` : ''}`

  const actions = useMemo<LegalDocumentActions>(
    () => ({
      canWrite, canCreate, canDelete,
      onEdit: (doc) => setDialog({ kind: 'edit', doc }),
      onRenew: (doc) => setDialog({ kind: 'renew', doc }),
      onScan: (doc) => setDialog({ kind: 'scan', doc }),
      onToggleActive: async (doc) => {
        const stopping = doc.is_active
        const ok = await confirm({
          title: stopping ? 'Ngưng giấy?' : 'Dùng lại giấy?',
          message: stopping ? `Giấy ${label(doc)} ngưng thì không còn tính vào tình trạng hạn của hồ sơ và không được nhắc hạn nữa. Bản quét vẫn giữ.` : `Giấy ${label(doc)} sẽ tính lại vào tình trạng hạn của hồ sơ.`,
          confirmLabel: stopping ? 'Ngưng giấy' : 'Dùng lại',
          tone: stopping ? 'danger' : 'default',
        })
        if (!ok) return
        try {
          await updateDocument.mutateAsync({ id: doc.id, body: { is_active: !stopping } })
          toast.success(stopping ? 'Đã ngưng giấy' : 'Đã dùng lại giấy')
        } catch (error) {
          toast.error(extractErrorMessage(error))
        }
      },
      onDelete: async (doc) => {
        const ok = await confirm({ title: 'Xóa giấy?', message: `Xóa hẳn giấy ${label(doc)} và bản quét đính kèm. Không hoàn tác được. Muốn giữ lịch sử thì dùng Ngưng.`, confirmLabel: 'Xóa giấy' })
        if (!ok) return
        try {
          await removeDocument.mutateAsync(doc.id)
          toast.success('Đã xóa giấy')
        } catch (error) {
          toast.error(extractErrorMessage(error))
        }
      },
    }),
    [canWrite, canCreate, canDelete, updateDocument, removeDocument],
  )
  const shown = showInactive ? record.documents : record.documents.filter((d) => d.is_active)
  const hiddenCount = record.documents.length - record.documents.filter((d) => d.is_active).length

  return (
    <section className="space-y-3 max-md:space-y-1">
      {/*  MỘT hàng đầu mục: tên + số giấy đang hiện bên trái, công tắc và nút thêm bên phải. Bảng bên dưới không vẽ thêm hàng công cụ nào. */}
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-2">
        <h4 className="flex items-center gap-2 text-sm font-semibold">
          Giấy tờ
          <span className="rounded-full bg-muted px-1.5 text-xs font-medium tabular-nums text-muted-foreground">{shown.length}</span>
        </h4>
        <div className="ml-auto flex flex-wrap items-center justify-end gap-x-3 gap-y-2 max-md:contents">
          {/*  Không có giấy ngưng thì không vẽ công tắc (bật lên cũng không thêm dòng nào). Điện thoại: công tắc xuống hàng dưới, tên mục và nút thêm giữ một hàng. */}
          {hiddenCount > 0 && <div className="flex items-center gap-2 max-md:order-last max-md:w-full">
            <Switch id={`show-inactive-${record.id}`} checked={showInactive} onCheckedChange={setShowInactive} />
            <Label htmlFor={`show-inactive-${record.id}`} className="text-xs font-normal text-muted-foreground">Hiện giấy đã ngưng ({hiddenCount})</Label>
          </div>}
          {canCreate && (
            <Button type="button" size="sm" className="max-md:gap-1 max-md:px-2.5 max-md:text-[13px]" onClick={() => setDialog({ kind: 'add' })}>
              <Plus className="size-4" />
              Thêm giấy
            </Button>
          )}
        </div>
      </div>
      <LegalDocumentTable documents={shown} actions={actions} highlightId={highlightId} />
      {dialog?.kind === 'add' && <LegalDocumentFormDialog record={record} onClose={() => setDialog(null)} onCreated={(doc) => setDialog({ kind: 'scan', doc })} />}
      {dialog?.kind === 'edit' && <LegalDocumentFormDialog record={record} document={dialog.doc} onClose={() => setDialog(null)} />}
      {dialog?.kind === 'renew' && <LegalDocumentRenewDialog old={dialog.doc} onClose={() => setDialog(null)} />}
      {dialog?.kind === 'scan' && <LegalDocumentScanSheet documentId={dialog.doc.id} title={label(dialog.doc)} onClose={() => setDialog(null)} />}
    </section>
  )
}
