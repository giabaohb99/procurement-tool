import { LEGAL_DOC_TYPE } from '@/shared/constants/statuses'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { Switch } from '@/shared/ui/switch'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { DOC_LIMITS, type DocumentForm } from '../utils/legal-document-form'
import { BomOptionSelect } from './bom-option-select'
import { LEGAL_DIALOG_FIELD } from './legal-dialog-style'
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

interface SwitchRowProps {
  id: string
  title: string
  hint: string
  checked: boolean
  onCheckedChange: (value: boolean) => void
}

/** Một lựa chọn bật tắt: tên và câu giải thích nhỏ bên trái, công tắc bên phải. Cả hàng là nhãn nên bấm đâu cũng bật được. */
function SwitchRow({ id, title, hint, checked, onCheckedChange }: SwitchRowProps) {
  return (
    <div className="flex items-center justify-between gap-3">
      <Label htmlFor={id} className="min-w-0 flex-1 cursor-pointer flex-col items-start gap-0.5 py-1.5">
        <span className="text-sm font-medium">{title}</span>
        <span className="text-xs font-normal text-muted-foreground">{hint}</span>
      </Label>
      <Switch id={id} checked={checked} onCheckedChange={onCheckedChange} />
    </div>
  )
}

/** Điện thoại: hai ô ngày một hàng chỉ còn chừng 105 đến 140px, bỏ biểu tượng lịch để ngày đã chọn không bị cắt thành `15/01/20…`. */
const DATE_BOX = 'max-sm:gap-1 max-sm:px-2 max-sm:text-[13px] max-sm:has-[>svg]:px-2 max-sm:[&>svg]:hidden'

/**
 * Các ô của một giấy pháp lý, dùng chung cho hộp *Thêm / Sửa giấy* và hộp *Gia hạn* (phase 03 mục 3.6): loại, số, ngày cấp,
 * hiệu lực từ, đến, vô hạn (tắt ô *Đến* và xóa ngày đó khi lưu), đang gia hạn + ghi chú gia hạn, nơi gia công liên quan, ghi chú.
 * Ô ngày là `DatePicker` chuẩn (chuỗi `yyyy-mm-dd`). Enter trong ô không lưu.
 * Bố cục (duoc-CR-862): điện thoại hai cột, ô ngắn đứng cặp (số + ngày cấp, từ + đến); màn rộng ba ô ngày một hàng.
 */
export function LegalDocumentFields({ form, onChange, supplierLabel, lockType, idPrefix = 'legal-doc' }: LegalDocumentFieldsProps) {
  return (
    <div className="grid grid-cols-2 gap-x-3 gap-y-3 sm:grid-cols-6">
      <div className={cn(LEGAL_DIALOG_FIELD, 'col-span-2 sm:col-span-3')}>
        <Label>Loại giấy</Label>
        <BomOptionSelect ariaLabel="Loại giấy" value={form.doc_type} options={LEGAL_DOC_TYPE} disabled={lockType} onChange={(v) => onChange({ doc_type: v })} />
      </div>
      <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-3')}>
        <Label htmlFor={`${idPrefix}-no`}>Số giấy</Label>
        <Input id={`${idPrefix}-no`} maxLength={DOC_LIMITS.docNo} value={form.doc_no} onChange={(e) => onChange({ doc_no: e.target.value })} onKeyDown={blockEnter} />
      </div>
      <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
        <Label htmlFor={`${idPrefix}-issued`}>Ngày cấp</Label>
        <DatePicker className={DATE_BOX} id={`${idPrefix}-issued`} value={form.issued_date} onChange={(v) => onChange({ issued_date: v })} />
      </div>
      <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
        <Label htmlFor={`${idPrefix}-from`}>Hiệu lực từ</Label>
        <DatePicker className={DATE_BOX} id={`${idPrefix}-from`} value={form.valid_from} onChange={(v) => onChange({ valid_from: v })} />
      </div>
      <div className={cn(LEGAL_DIALOG_FIELD, 'sm:col-span-2')}>
        <Label htmlFor={`${idPrefix}-to`}>Hiệu lực đến</Label>
        <DatePicker className={DATE_BOX} id={`${idPrefix}-to`} value={form.is_perpetual ? '' : form.valid_to} disabled={form.is_perpetual} placeholder={form.is_perpetual ? 'Vô hạn' : 'Chọn ngày'} onChange={(v) => onChange({ valid_to: v })} />
      </div>
      <div className="col-span-2 grid gap-x-6 sm:col-span-6 sm:grid-cols-2">
        <SwitchRow id={`${idPrefix}-perpetual`} title="Vô hạn" hint="Giấy không có ngày hết hạn" checked={form.is_perpetual} onCheckedChange={(v) => onChange({ is_perpetual: v })} />
        <SwitchRow id={`${idPrefix}-renewing`} title="Đang gia hạn" hint="Hết hạn nhưng đã nộp hồ sơ gia hạn" checked={form.is_renewing} onCheckedChange={(v) => onChange({ is_renewing: v })} />
      </div>
      {form.is_renewing && (
        <div className={cn(LEGAL_DIALOG_FIELD, 'col-span-2 sm:col-span-6')}>
          <Label htmlFor={`${idPrefix}-renewal-note`}>Ghi chú gia hạn</Label>
          <Textarea id={`${idPrefix}-renewal-note`} maxLength={DOC_LIMITS.renewalNote} rows={2} value={form.renewal_note} onChange={(e) => onChange({ renewal_note: e.target.value })} />
        </div>
      )}
      <div className={cn(LEGAL_DIALOG_FIELD, 'col-span-2 sm:col-span-6')}>
        <Label>Nơi gia công liên quan</Label>
        <LegalRefPicker kind="supplier" ariaLabel="Nơi gia công liên quan" value={form.supplier_id} currentLabel={supplierLabel} placeholder="Chọn nơi gia công" onPick={(id) => onChange({ supplier_id: id })} />
      </div>
      <div className={cn(LEGAL_DIALOG_FIELD, 'col-span-2 sm:col-span-6')}>
        <Label htmlFor={`${idPrefix}-note`}>Ghi chú</Label>
        <Textarea id={`${idPrefix}-note`} maxLength={DOC_LIMITS.note} rows={2} value={form.note} onChange={(e) => onChange({ note: e.target.value })} />
      </div>
    </div>
  )
}
