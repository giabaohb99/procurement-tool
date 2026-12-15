import { LEGAL_DOC_TYPE } from '@/shared/constants/statuses'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Switch } from '@/shared/ui/switch'
import { Textarea } from '@/shared/ui/textarea'
import { DOC_LIMITS, type DocumentForm } from '../utils/legal-document-form'
import { BomOptionSelect } from './bom-option-select'
import { LegalRefPicker } from './legal-ref-picker'

const blockEnter = (e: React.KeyboardEvent) => e.key === 'Enter' && e.preventDefault()

interface LegalDocumentFieldsProps {
  form: DocumentForm
  onChange: (patch: Partial<DocumentForm>) => void
  /** Tên nơi gia công đang chọn (BE-9), để ô hiện đúng tên kể cả khi nơi đó không nằm trong 50 dòng đầu. */
  supplierLabel: string
  /** Gia hạn: loại giấy theo giấy cũ, không đổi được. */
  lockType?: boolean
  /** Hộp nằm trong hộp khác (hiếm): id ô để nhãn trỏ đúng. */
  idPrefix?: string
}

/**
 * Các ô của một giấy pháp lý, dùng chung cho hộp *Thêm / Sửa giấy* và hộp *Gia hạn* (phase 03 mục 3.6): loại, số, ngày cấp,
 * hiệu lực từ, đến, vô hạn (tắt ô *Đến* và xóa ngày đó khi lưu), đang gia hạn + ghi chú gia hạn, nơi gia công liên quan, ghi chú.
 * Ô ngày là `DatePicker` chuẩn (chuỗi `yyyy-mm-dd`). Enter trong ô không lưu.
 */
export function LegalDocumentFields({ form, onChange, supplierLabel, lockType, idPrefix = 'legal-doc' }: LegalDocumentFieldsProps) {
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      <div className="space-y-1">
        <Label>Loại giấy</Label>
        <BomOptionSelect ariaLabel="Loại giấy" value={form.doc_type} options={LEGAL_DOC_TYPE} disabled={lockType} className="h-9" onChange={(v) => onChange({ doc_type: v })} />
      </div>
      <div className="space-y-1">
        <Label htmlFor={`${idPrefix}-no`}>Số giấy</Label>
        <Input id={`${idPrefix}-no`} maxLength={DOC_LIMITS.docNo} value={form.doc_no} onChange={(e) => onChange({ doc_no: e.target.value })} onKeyDown={blockEnter} />
      </div>
      <div className="space-y-1">
        <Label>Ngày cấp</Label>
        <DatePicker value={form.issued_date} onChange={(v) => onChange({ issued_date: v })} />
      </div>
      <div className="space-y-1">
        <Label>Hiệu lực từ</Label>
        <DatePicker value={form.valid_from} onChange={(v) => onChange({ valid_from: v })} />
      </div>
      <div className="space-y-1">
        <Label>Hiệu lực đến</Label>
        <DatePicker value={form.is_perpetual ? '' : form.valid_to} disabled={form.is_perpetual} placeholder={form.is_perpetual ? 'Vô hạn' : 'Chọn ngày'} onChange={(v) => onChange({ valid_to: v })} />
      </div>
      <div className="flex items-end gap-2 pb-1.5">
        <Switch id={`${idPrefix}-perpetual`} checked={form.is_perpetual} onCheckedChange={(v) => onChange({ is_perpetual: v })} />
        <Label htmlFor={`${idPrefix}-perpetual`}>Vô hạn (không có ngày hết hạn)</Label>
      </div>
      <div className="flex items-center gap-2 sm:col-span-2">
        <Switch id={`${idPrefix}-renewing`} checked={form.is_renewing} onCheckedChange={(v) => onChange({ is_renewing: v })} />
        <Label htmlFor={`${idPrefix}-renewing`}>Đang gia hạn (hết hạn nhưng đã nộp hồ sơ gia hạn)</Label>
      </div>
      {form.is_renewing && (
        <div className="space-y-1 sm:col-span-2">
          <Label htmlFor={`${idPrefix}-renewal-note`}>Ghi chú gia hạn</Label>
          <Input id={`${idPrefix}-renewal-note`} maxLength={DOC_LIMITS.renewalNote} value={form.renewal_note} onChange={(e) => onChange({ renewal_note: e.target.value })} onKeyDown={blockEnter} />
        </div>
      )}
      <div className="space-y-1 sm:col-span-2">
        <Label>Nơi gia công liên quan</Label>
        <LegalRefPicker kind="supplier" ariaLabel="Nơi gia công liên quan" value={form.supplier_id} currentLabel={supplierLabel} onPick={(id) => onChange({ supplier_id: id })} />
      </div>
      <div className="space-y-1 sm:col-span-2">
        <Label htmlFor={`${idPrefix}-note`}>Ghi chú</Label>
        <Textarea id={`${idPrefix}-note`} maxLength={DOC_LIMITS.note} rows={3} value={form.note} onChange={(e) => onChange({ note: e.target.value })} />
      </div>
    </div>
  )
}
