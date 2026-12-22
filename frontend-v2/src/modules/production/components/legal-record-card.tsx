import { MoreHorizontal, Pencil } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { cn } from '@/shared/utils/cn'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { useLegalRefOptions } from '../hooks/use-legal-ref-options'
import type { LegalRecord } from '../types/legal'
import { LegalPartiesDialog } from './legal-parties-dialog'
import { LegalRecordDocumentsSection } from './legal-record-documents-section'
import { LegalRecordFormDialog } from './legal-record-form-dialog'
import { LegalPartiesSection, LegalRecordInfoSection, LegalScopesSection } from './legal-record-sections'
import { LegalScopesDialog } from './legal-scopes-dialog'
import { ExpiryStateBadge, LegalBizStatusBadge } from './legal-state-badge'

type RecordDialog = 'edit' | 'parties' | 'scopes' | null

/**
 * Thẻ một hồ sơ pháp lý (phase 03 mục 3.4, 3.5). Ba tầng: dải đầu thẻ (số hồ sơ, nhãn tình trạng hạn của cả hồ sơ, nhãn tình trạng kinh
 * doanh, hình thức sở hữu chữ mờ, nút bên phải); thân hai cột ở khổ rộng (trái *Thông tin*, phải *Các bên* + *Phạm vi áp dụng*); cuối là *Giấy tờ*. Nút Sửa và menu *Ngưng / Xóa* gác theo `legal_name.write` / `delete`. Xóa hỏi lại và nói rõ
 * số bên, giấy tờ, phạm vi, tệp bản quét đi theo. Điện thoại (duoc-CR-861): đầu thẻ chỉ còn ba chấm,
 * nút *Sửa hồ sơ* xuống khối *Thông tin* cho cùng chỗ, cùng kiểu với hai nút sửa kia. Có `id="record-<id>"` để màn *Giấy sắp hết hạn* cuộn tới.
 */
export function LegalRecordCard({ record, highlightDocId }: { record: LegalRecord; highlightDocId?: number | null }) {
  const { can } = usePermission()
  const { updateRecord, removeRecord } = useLegalMutations()
  const refs = useLegalRefOptions(record.invoice_in_company_id !== null)
  const [dialog, setDialog] = useState<RecordDialog>(null)
  const isMobile = useIsMobile()
  const canWrite = can('legal_name', 'write')
  const canDelete = can('legal_name', 'delete')
  const invoiceCompany = record.invoice_in_company_id
    ? (refs.companyOptions.find((o) => o.value === String(record.invoice_in_company_id))?.label ?? `Công ty #${record.invoice_in_company_id}${can('company', 'read') ? '' : ' (không đủ quyền xem tên)'}`)
    : ''

  const toggleActive = async () => {
    const stopping = record.is_active
    const ok = await confirm({
      title: stopping ? 'Ngưng hồ sơ?' : 'Dùng lại hồ sơ?',
      message: stopping ? `Hồ sơ số ${record.record_no} ngưng thì không còn tính khi kiểm pháp lý của mã và không được nhắc hạn.` : `Hồ sơ số ${record.record_no} sẽ tính lại khi kiểm pháp lý.`,
      confirmLabel: stopping ? 'Ngưng hồ sơ' : 'Dùng lại',
      tone: stopping ? 'danger' : 'default',
    })
    if (!ok) return
    try {
      await updateRecord.mutateAsync({ id: record.id, body: { is_active: !stopping } })
      toast.success(stopping ? 'Đã ngưng hồ sơ' : 'Đã dùng lại hồ sơ')
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }
  const remove = async () => {
    const ok = await confirm({
      title: 'Xóa hồ sơ?',
      message: `Xóa hồ sơ số ${record.record_no} kéo theo ${record.parties.length} bên, ${record.documents.length} giấy tờ (kèm bản quét), ${record.scopes.length} dòng phạm vi. Không hoàn tác được. Muốn giữ lịch sử thì dùng Ngưng.`,
      confirmLabel: 'Xóa hồ sơ',
    })
    if (!ok) return
    try {
      await removeRecord.mutateAsync(record.id)
      toast.success('Đã xóa hồ sơ')
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }

  return (
    <Card id={`record-${record.id}`} className={cn('scroll-mt-24 gap-0 overflow-hidden p-0', !record.is_active && 'opacity-70')}>
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-2 border-b bg-muted/40 px-4 py-2.5 max-md:flex-nowrap max-md:items-start max-md:px-3">
        <div className="flex min-w-0 flex-[1_1_14rem] flex-wrap items-center gap-x-2 gap-y-1">
          <h3 className="text-sm font-semibold max-md:-order-2">Hồ sơ số {record.record_no}</h3>
          {record.is_active ? <ExpiryStateBadge state={record.state} label={record.state_label} /> : <Badge variant="secondary" className="border-0 bg-muted text-muted-foreground">Hồ sơ ngưng</Badge>}
          <LegalBizStatusBadge status={record.biz_status} label={record.biz_status_label} />
          <span className="text-xs text-muted-foreground max-md:-order-1 max-md:basis-[calc(100%-6rem)]">{record.ownership_type_label}</span>
        </div>
        {(canWrite || canDelete) && (
          <div className="ml-auto flex shrink-0 items-center gap-1 max-md:-mr-1.5 max-md:-mt-1.5">
            {canWrite && !isMobile && (
              <Button type="button" variant="outline" size="sm" onClick={() => setDialog('edit')}>
                <Pencil className="size-3.5" />
                Sửa hồ sơ
              </Button>
            )}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button type="button" variant="ghost" size="icon-sm" aria-label={`Thao tác hồ sơ số ${record.record_no}`}>
                  <MoreHorizontal className="size-4" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                {canWrite && <DropdownMenuItem onSelect={() => void toggleActive()}>{record.is_active ? 'Ngưng hồ sơ' : 'Dùng lại hồ sơ'}</DropdownMenuItem>}
                {canDelete && (
                  <>
                    {canWrite && <DropdownMenuSeparator />}
                    <DropdownMenuItem variant="destructive" onSelect={() => void remove()}>Xóa hồ sơ</DropdownMenuItem>
                  </>
                )}
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        )}
      </div>
      <div className="grid gap-x-10 gap-y-5 p-4 max-md:gap-y-0 max-md:divide-y max-md:px-3 max-md:py-0 lg:grid-cols-2">
        <LegalRecordInfoSection record={record} invoiceCompany={invoiceCompany} onEdit={canWrite && isMobile ? () => setDialog('edit') : undefined} />
        <div className="space-y-5 max-md:space-y-0 max-md:divide-y">
          <LegalPartiesSection parties={record.parties} onEdit={canWrite ? () => setDialog('parties') : undefined} />
          <LegalScopesSection scopes={record.scopes} onEdit={canWrite ? () => setDialog('scopes') : undefined} />
        </div>
      </div>
      <div className="border-t p-4 max-md:px-3 max-md:py-2.5">
        <LegalRecordDocumentsSection record={record} highlightId={highlightDocId} />
      </div>
      {dialog === 'edit' && <LegalRecordFormDialog nameId={record.legal_name_id} record={record} onClose={() => setDialog(null)} />}
      {dialog === 'parties' && <LegalPartiesDialog record={record} onClose={() => setDialog(null)} />}
      {dialog === 'scopes' && <LegalScopesDialog record={record} onClose={() => setDialog(null)} />}
    </Card>
  )
}
