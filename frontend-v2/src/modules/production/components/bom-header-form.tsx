import { useState } from 'react'
import { Link } from 'react-router-dom'

import { cn } from '@/shared/utils/cn'
import { appRoutes } from '@/shared/constants/app-routes'
import { BOM_PURPOSE, BOM_PURPOSE_CODE } from '@/shared/constants/statuses'
import { CopyButton } from '@/shared/ui/copy-button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import type { BomRefOptions } from '../hooks/use-bom-ref-options'
import type { BomDetail } from '../types/bom'
import type { BomDraftHeader } from '../utils/bom-draft'
import { DECIMAL_PLACES } from '../utils/decimal-text'
import { isBomScopeLocked } from '../utils/bom-actions'
import { BomOptionSelect } from './bom-option-select'
import { DecimalTextInput } from './decimal-text-input'

interface BomHeaderFormProps {
  bom: BomDetail
  header: BomDraftHeader
  onChange: (patch: Partial<BomDraftHeader>) => void
  /** Ô số đầu phiếu báo đang chứa chữ sai (xem `DecimalTextInput.onInvalidChange`). */
  onInvalid: (key: string, invalid: boolean) => void
  options: BomRefOptions
  disabled: boolean
}

/** `wide`: ở điện thoại (lưới hai cột) ô chiếm cả hàng; ô ngắn thì xếp đôi để đầu phiếu không dài thành một cột. */
function Field({ label, children, className, wide }: { label: string; children: React.ReactNode; className?: string; wide?: boolean }) {
  return (
    <div className={cn('min-w-0', className ?? 'space-y-1', wide && 'max-sm:col-span-2')}>
      <Label>{label}</Label>
      {children}
    </div>
  )
}

/** Giá trị đang có mà không nằm trong danh mục (nơi làm thứ 51, đơn vị đã ngưng) được chèn vào với TÊN, không hiện số id thô (rà mã N5). */
function withCurrent(options: SearchSelectOption[], id: number | null, name: string): SearchSelectOption[] {
  if (!id || options.some((o) => o.value === String(id))) return options
  return [{ value: String(id), label: name || `#${id}` }, ...options]
}

/** Số nguyên không âm gõ bằng chữ số (quy cách thùng, hộp): lọc ký tự lạ ngay lúc gõ, trần 1.000.000 như máy chủ. Cho xóa trống tạm (trống = 0). */
function PackInput({ value, onChange, disabled, label }: { value: number; onChange: (v: number) => void; disabled: boolean; label: string }) {
  const [text, setText] = useState(String(value))
  if (Number(text || 0) !== value) setText(String(value))
  return (
    <Input
      aria-label={label} inputMode="numeric" maxLength={7} value={text} disabled={disabled}
      onChange={(e) => {
        const digits = e.target.value.replace(/\D/g, '')
        setText(digits)
        onChange(Math.min(Number(digits || 0), 1_000_000))
      }}
      onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()}
    />
  )
}

/** Giá trị đang có nhưng người xem không đủ quyền đọc danh mục: hiện chỉ xem kèm câu giải thích, không dựng ô rỗng ăn 403 (phase 02 mục 3). */
function NoPermission({ text }: { text: string }) {
  return (
    <div className="space-y-0.5">
      <ReadOnlyValue>{text || '—'}</ReadOnlyValue>
      <span className="text-xs text-muted-foreground">Không đủ quyền chọn</span>
    </div>
  )
}

/** Đầu phiếu của bản định mức ở chế độ sửa (nháp, chờ duyệt). Không có thẻ form: Enter trong ô không làm gì (phase 02 mục 4.14). */
export function BomHeaderForm({ bom, header, onChange, onInvalid, options, disabled }: BomHeaderFormProps) {
  //  Chỉ bản thay mới khóa (ReadOnlyValue); đang lưu thì ô chỉ `disabled`, không đổi kiểu và không hiện tên cũ.
  const scopeLocked = isBomScopeLocked(bom)
  const tax = header.purpose === BOM_PURPOSE_CODE.TAX
  return (
    <section className="space-y-3 rounded-lg border bg-card p-3 sm:p-4">
      <div className="grid grid-cols-2 gap-x-2.5 gap-y-2.5 sm:gap-3 lg:grid-cols-4">
        <Field label="Mã bản" wide>
          <div className="flex items-center gap-1"><ReadOnlyValue className="flex-1">{bom.code}</ReadOnlyValue><CopyButton value={bom.code} label="mã bản" /></div>
        </Field>
        <Field label="Mã sản phẩm" className="space-y-1 lg:col-span-3" wide>
          <ReadOnlyValue>
            <Link to={`${appRoutes.production.productDetail(bom.product_id)}?tab=bom`} className="text-primary hover:underline">{bom.product_code} · {bom.product_name}</Link>
          </ReadOnlyValue>
        </Field>
        <Field label="Làm tại" wide>
          {scopeLocked ? <ReadOnlyValue>{bom.processor_name || 'Làm trong nhà'}</ReadOnlyValue> : options.canProcessors ? (
            <SearchSelect ariaLabel="Làm tại" value={header.processor_id ? String(header.processor_id) : ''} options={withCurrent(options.processorOptions, header.processor_id, bom.processor_name)} disabled={disabled} clearable placeholder="Làm trong nhà"
              onChange={(v) => onChange({ processor_id: v === '' ? null : Number(v) })} />
          ) : <NoPermission text={bom.processor_name || 'Làm trong nhà'} />}
        </Field>
        <Field label="Mục đích" wide={tax}>
          {scopeLocked ? <ReadOnlyValue>{bom.purpose_label}</ReadOnlyValue> : (
            <BomOptionSelect ariaLabel="Mục đích" value={header.purpose} options={BOM_PURPOSE} className="h-9" disabled={disabled}
              onChange={(v) => onChange({ purpose: v, company_id: v === BOM_PURPOSE_CODE.TAX ? header.company_id : null })} />
          )}
        </Field>
        {tax && (
          <Field label="Công ty" wide>
            {scopeLocked ? <ReadOnlyValue>{bom.company_name || '—'}</ReadOnlyValue> : options.canCompanies ? (
              <SearchSelect ariaLabel="Công ty" value={header.company_id ? String(header.company_id) : ''} options={withCurrent(options.companyOptions, header.company_id, bom.company_name)} disabled={disabled} placeholder="Chọn công ty"
                onChange={(v) => onChange({ company_id: v === '' ? null : Number(v) })} />
            ) : <NoPermission text={bom.company_name} />}
          </Field>
        )}
        <Field label="Quy cách thùng"><PackInput label="Quy cách thùng" value={header.carton_qty} disabled={disabled} onChange={(v) => onChange({ carton_qty: v })} /></Field>
        <Field label="Quy cách hộp"><PackInput label="Quy cách hộp" value={header.box_qty} disabled={disabled} onChange={(v) => onChange({ box_qty: v })} /></Field>
        <Field label="Lượng gốc">
          <DecimalTextInput aria-label="Lượng gốc" onInvalidChange={(b) => onInvalid('header:base_qty', b)} value={header.base_qty} maxDecimals={DECIMAL_PLACES.baseQty} disabled={disabled} onChange={(v) => onChange({ base_qty: v })} />
        </Field>
        <Field label="Đơn vị gốc">
          {options.canUnits ? (
            <SearchSelect ariaLabel="Đơn vị gốc" value={header.base_unit_id ? String(header.base_unit_id) : ''} options={withCurrent(options.unitOptions, header.base_unit_id, bom.base_unit_name)} disabled={disabled}
              onChange={(v) => onChange({ base_unit_id: v === '' ? null : Number(v) })} />
          ) : <NoPermission text={bom.base_unit_name} />}
        </Field>
        <Field label="Tỷ trọng">
          <DecimalTextInput aria-label="Tỷ trọng" onInvalidChange={(b) => onInvalid('header:density', b)} value={header.density} maxDecimals={DECIMAL_PLACES.density} disabled={disabled} onChange={(v) => onChange({ density: v })} />
        </Field>
        <Field label="Hiệu lực từ"><DatePicker value={header.valid_from ?? ''} disabled={disabled} onChange={(v) => onChange({ valid_from: v || null })} /></Field>
        <Field label="Hiệu lực đến"><DatePicker value={header.valid_to ?? ''} disabled={disabled} onChange={(v) => onChange({ valid_to: v || null })} /></Field>
        <Field label="Ghi chú" className="space-y-1 col-span-2 lg:col-span-4">
          <Input aria-label="Ghi chú" value={header.note} maxLength={500} disabled={disabled} onChange={(e) => onChange({ note: e.target.value })} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} />
        </Field>
      </div>
    </section>
  )
}
