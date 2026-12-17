import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { LEGAL_BIZ_STATUS, LEGAL_BIZ_STATUS_CODE, LEGAL_OWNERSHIP, LEGAL_SUPPLY_MODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { Textarea } from '@/shared/ui/textarea'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { useLegalRefOptions } from '../hooks/use-legal-ref-options'
import type { LegalRecord, LegalRecordPatch } from '../types/legal'
import { BomOptionSelect } from './bom-option-select'

const blockEnter = (e: React.KeyboardEvent) => e.key === 'Enter' && e.preventDefault()
const URL_PATTERN = /^https?:\/\//i

interface LegalRecordFormDialogProps {
  nameId: number
  /** Có `record` là SỬA hồ sơ đó; không có là THÊM hồ sơ (số hồ sơ tự tăng). */
  record?: LegalRecord
  onClose: () => void
}

/**
 * Hộp *Thêm hồ sơ* / *Sửa hồ sơ* (phase 03 mục 3.4): tình trạng kinh doanh, hình thức sở hữu, cách có hàng, công ty nhận hóa đơn,
 * đường dẫn hồ sơ (chỉ nhận `http://` hoặc `https://`, chặn `javascript:` ngay ở ô), số hồ sơ nguồn (chỉ khi thêm), ghi chú.
 * Thiếu `company.read` thì ô công ty chỉ xem (giữ nguyên giá trị). Sửa chỉ gửi ô đã đổi.
 */
export function LegalRecordFormDialog({ nameId, record, onClose }: LegalRecordFormDialogProps) {
  const once = useSingleFlight()
  const { can } = usePermission()
  const { createRecord, updateRecord } = useLegalMutations()
  const refs = useLegalRefOptions(true)
  const [biz, setBiz] = useState(record?.biz_status ?? LEGAL_BIZ_STATUS_CODE.IN_BUSINESS)
  const [ownership, setOwnership] = useState(record?.ownership_type ?? 0)
  const [supply, setSupply] = useState(record?.supply_mode ?? 0)
  const [invoiceCompany, setInvoiceCompany] = useState<number | null>(record?.invoice_in_company_id ?? null)
  const [url, setUrl] = useState(record?.document_url ?? '')
  const [sourceRef, setSourceRef] = useState('')
  const [note, setNote] = useState(record?.note ?? '')
  const urlBad = url.trim() !== '' && !URL_PATTERN.test(url.trim())

  const submit = () =>
    once(async () => {
      if (urlBad) return void toast.error('Link thư mục hồ sơ gốc phải bắt đầu bằng http:// hoặc https://')
      try {
        if (record) {
          const patch: LegalRecordPatch = {}
          if (biz !== record.biz_status) patch.biz_status = biz
          if (ownership !== record.ownership_type) patch.ownership_type = ownership
          if (supply !== record.supply_mode) patch.supply_mode = supply
          if (invoiceCompany !== record.invoice_in_company_id) patch.invoice_in_company_id = invoiceCompany
          if (url.trim() !== record.document_url) patch.document_url = url.trim()
          if (note.trim() !== record.note) patch.note = note.trim()
          if (Object.keys(patch).length > 0) await updateRecord.mutateAsync({ id: record.id, body: patch })
          toast.success('Đã cập nhật hồ sơ')
        } else {
          await createRecord.mutateAsync({
            nameId,
            body: {
              biz_status: biz, ownership_type: ownership, supply_mode: supply, invoice_in_company_id: invoiceCompany,
              document_url: url.trim(), note: note.trim(), source_ref: sourceRef.trim() || null,
            },
          })
          toast.success('Đã thêm hồ sơ')
        }
        onClose()
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  const companyOptions =
    invoiceCompany !== null && !refs.companyOptions.some((o) => o.value === String(invoiceCompany))
      ? [{ value: String(invoiceCompany), label: `#${invoiceCompany}` }, ...refs.companyOptions]
      : refs.companyOptions

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{record ? `Sửa hồ sơ số ${record.record_no}` : 'Thêm hồ sơ'}</DialogTitle>
          <DialogDescription>Bên, phạm vi áp dụng và giấy tờ của hồ sơ thêm ở thẻ hồ sơ sau khi lưu.</DialogDescription>
        </DialogHeader>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="space-y-1">
            <Label>Tình trạng kinh doanh</Label>
            <BomOptionSelect ariaLabel="Tình trạng kinh doanh" value={biz} options={LEGAL_BIZ_STATUS} className="h-9" onChange={setBiz} />
          </div>
          <div className="space-y-1">
            <Label>Hình thức sở hữu</Label>
            <BomOptionSelect ariaLabel="Hình thức sở hữu" value={ownership} options={LEGAL_OWNERSHIP} className="h-9" onChange={setOwnership} />
          </div>
          <div className="space-y-1">
            <Label>Cách có hàng</Label>
            <BomOptionSelect ariaLabel="Cách có hàng" value={supply} options={LEGAL_SUPPLY_MODE} className="h-9" onChange={setSupply} />
          </div>
          <div className="space-y-1">
            <Label>Công ty nhận hóa đơn</Label>
            {can('company', 'read') ? (
              <SearchSelect
                ariaLabel="Công ty nhận hóa đơn"
                value={invoiceCompany === null ? '' : String(invoiceCompany)}
                options={companyOptions}
                clearable
                placeholder="Chưa chọn"
                onChange={(v) => v !== String(invoiceCompany ?? '') && setInvoiceCompany(v === '' ? null : Number(v))}
              />
            ) : (
              <span className="text-sm text-muted-foreground">{invoiceCompany ? `#${invoiceCompany}` : 'Chưa chọn'} (không đủ quyền chọn công ty)</span>
            )}
          </div>
          <div className="space-y-1 sm:col-span-2">
            {/* 17/12/2026 (anh Được: "link ai biết link gì"): nhãn nói rõ đây là THƯ MỤC đang chứa bộ hồ sơ gốc, kèm câu chỉ chỗ tải bản quét. */}
            <Label htmlFor="legal-record-url">Thư mục hồ sơ gốc</Label>
            <p className="text-xs text-muted-foreground">Dán link thư mục đang lưu bộ hồ sơ này (Google Drive, máy chủ tệp). Bản quét từng giấy thì tải lên ở mục Giấy tờ sau khi lưu.</p>
            <Input id="legal-record-url" maxLength={500} inputMode="url" value={url} aria-invalid={urlBad} placeholder="https://drive.google.com/…" onChange={(e) => setUrl(e.target.value)} onKeyDown={blockEnter} />
            {urlBad && <p role="alert" className="text-xs text-destructive">Phải bắt đầu bằng http:// hoặc https://</p>}
          </div>
          {!record && (
            <div className="space-y-1 sm:col-span-2">
              <Label htmlFor="legal-record-source">Số hồ sơ nguồn (nếu có)</Label>
              <Input id="legal-record-source" maxLength={100} value={sourceRef} onChange={(e) => setSourceRef(e.target.value)} onKeyDown={blockEnter} />
            </div>
          )}
          <div className="space-y-1 sm:col-span-2">
            <Label htmlFor="legal-record-note">Ghi chú</Label>
            <Textarea id="legal-record-note" maxLength={500} rows={3} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={urlBad || createRecord.isPending || updateRecord.isPending} onClick={() => void submit()}>
            {record ? 'Lưu' : 'Thêm hồ sơ'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
