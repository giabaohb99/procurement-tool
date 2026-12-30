import { memo, useMemo } from 'react'

import { BOM_LINE_ROLE, BOM_LINE_ROLE_CODE, BOM_QTY_BASIS, BOM_SUPPLIER, BOM_SUPPLIER_CODE, type StatusOption } from '@/shared/constants/statuses'
import { Input } from '@/shared/ui/input'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import type { Product } from '../types/product'
import type { BomDraftLine } from '../utils/bom-draft'
import { describeQtyUnit, type BomOutputBase } from '../utils/bom-qty-meaning'
import { DECIMAL_PLACES } from '../utils/decimal-text'
import { listBrowseItemRoles } from '../utils/item-roles'
import { BomComponentPicker } from './bom-component-picker'
import { BomOptionSelect } from './bom-option-select'
import { BomPinSelect } from './bom-pin-select'
import { BomLazyCell } from './bom-lazy-cell'
import { BomLockedLineCell } from './bom-locked-line-cell'
import { DecimalTextInput } from './decimal-text-input'

/** Khóa ô của một dòng: bảng, thẻ 390 và hộp dòng dùng chung một bộ. */
export type BomLineField =
  | 'role' | 'component' | 'text' | 'pin' | 'qty' | 'basis' | 'unit' | 'loss' | 'supplied' | 'density' | 'same_as' | 'note'

/** Chung cho mọi ô; phải ĐỨNG YÊN giữa các lần gõ (nơi dựng `useMemo`) để `memo` có tác dụng. */
export interface BomLineCellContext {
  disabled: boolean
  unitOptions: SearchSelectOption[]
  canUnits: boolean
  /** Vai chọn được: chỉ vai thuộc các loại nội dung người dùng được sửa. */
  roleOptions: readonly StatusOption[]
  /** Lượng gốc + đơn vị gốc đang chọn ở đầu phiếu, để dưới ô lượng ghi *Cái / Chai*. */
  output: BomOutputBase
  onChange: (uid: string, patch: Partial<BomDraftLine>) => void
  /** Ô số báo đang chứa chữ sai hay không; khóa dạng `<uid>:<ô>` (xem `DecimalTextInput.onInvalidChange`). */
  onInvalid: (key: string, invalid: boolean) => void
}

interface BomLineCellProps {
  line: BomDraftLine
  field: BomLineField
  ctx: BomLineCellContext
  /** Dựng ô chọn thật ngay (hộp dòng); bảng và thẻ để lười (xem `BomLazyCell`). */
  eager?: boolean
}

const optionLabel = (options: readonly { value: string; label: string }[], value: number) => options.find((o) => o.value === String(value))?.label ?? ''

/** Ô đơn vị: giá trị đang có mà không nằm trong danh mục đang dùng (đơn vị đã ngưng) vẫn được chèn vào với TÊN, không hiện số id thô. */
function UnitSelect({ line, ctx }: { line: BomDraftLine; ctx: BomLineCellContext }) {
  const options = useMemo(
    () => (line.unit_id !== null && !ctx.unitOptions.some((o) => o.value === String(line.unit_id)) ? [{ value: String(line.unit_id), label: line.unit_name || `#${line.unit_id}` }, ...ctx.unitOptions] : ctx.unitOptions),
    [line.unit_id, line.unit_name, ctx.unitOptions],
  )
  return (
    <SearchSelect
      ariaLabel="Đơn vị" value={line.unit_id === null ? '' : String(line.unit_id)} options={options} disabled={ctx.disabled} clearable wrap size="sm"
      onChange={(v) => ctx.onChange(line.uid, { unit_id: v === '' ? null : Number(v), unit_name: options.find((o) => o.value === v)?.label ?? '' })}
    />
  )
}

/** Điền theo mã vừa chọn: xóa mô tả và ghim cũ; lượng trống thì `1` và đơn vị tồn của mã (phase 02 mục 4.4). */
function patchForPickedProduct(line: BomDraftLine, product: Product | null): Partial<BomDraftLine> {
  if (product === null) return { component_id: null, component_code: '', component_name: '', component_bom_id: null, component_bom_code: '' }
  const patch: Partial<BomDraftLine> = {
    component_id: product.id, component_code: product.code, component_name: product.name, component_text: '',
    component_bom_id: null, component_bom_code: '',
  }
  if (line.qty === null) patch.qty = '1'
  if (line.unit_id === null && product.stock_unit_id) {
    patch.unit_id = product.stock_unit_id
    patch.unit_name = product.unit ?? ''
  }
  return patch
}

function BomLineCellBase({ line, field, ctx, eager }: BomLineCellProps) {
  const { disabled, onChange } = ctx
  const uid = line.uid
  if (line.locked) return <BomLockedLineCell line={line} field={field} output={ctx.output} boxed={eager} />
  switch (field) {
    case 'role':
      return (
        <BomLazyCell eager={eager} ariaLabel="Vai" text={optionLabel(BOM_LINE_ROLE, line.line_role)} placeholder="Chọn vai">
          <BomOptionSelect ariaLabel="Vai" value={line.line_role} options={ctx.roleOptions} disabled={disabled} onChange={(v) => onChange(uid, { line_role: v })} />
        </BomLazyCell>
      )
    case 'component':
      return (
        <BomLazyCell eager={eager} ariaLabel="Mã thành phần" text={line.component_code ? `${line.component_code} · ${line.component_name}` : ''} placeholder={line.component_text ? `Chưa có mã: ${line.component_text}` : 'Chọn mã…'}>
          <BomComponentPicker
            ariaLabel="Mã thành phần"
            browseRoles={listBrowseItemRoles(line.line_role)}
            value={line.component_id}
            currentLabel={line.component_code ? `${line.component_code} · ${line.component_name}` : ''}
            disabled={disabled}
            onPick={(p) => onChange(uid, patchForPickedProduct(line, p))}
          />
        </BomLazyCell>
      )
    case 'text':
      return (
        <Input
          aria-label="Mô tả khi chưa có mã" value={line.component_text} maxLength={255} disabled={disabled || line.component_id !== null}
          placeholder={line.component_id !== null ? '' : 'Mô tả (khi chưa có mã)'}
          className="h-8" onChange={(e) => onChange(uid, { component_text: e.target.value })} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()}
        />
      )
    case 'pin':
      if (line.component_id === null) return <span className="text-muted-foreground">—</span>
      return (
        <BomLazyCell eager={eager} ariaLabel="Ghim bản" text={line.component_bom_id ? line.component_bom_code || `bản #${line.component_bom_id}` : ''} placeholder="Không ghim">
          <BomPinSelect
            componentId={line.component_id} pinnedId={line.component_bom_id} pinnedCode={line.component_bom_code} disabled={disabled}
            onChange={(id, code) => onChange(uid, { component_bom_id: id, component_bom_code: code })}
          />
        </BomLazyCell>
      )
    case 'qty': {
      const processorBlank = line.supplied_by === BOM_SUPPLIER_CODE.PROCESSOR && line.component_id === null
      return (
        <div>
          <DecimalTextInput aria-label="Lượng cần" onInvalidChange={(b) => ctx.onInvalid(`${uid}:qty`, b)} value={line.qty} maxDecimals={DECIMAL_PLACES.qty} groupThousands disabled={disabled} placeholder={processorBlank ? 'Nơi gia công tự tính' : ''} className="h-8 text-right" onChange={(v) => onChange(uid, { qty: v })} />
          <span className="mt-0.5 block text-right text-[11px] leading-tight text-muted-foreground [overflow-wrap:anywhere]">{describeQtyUnit(line.unit_name, line.qty_basis, ctx.output)}</span>
        </div>
      )
    }
    case 'basis':
      return (
        <BomLazyCell eager={eager} ariaLabel="Cách tính" text={optionLabel(BOM_QTY_BASIS, line.qty_basis)} placeholder="Cách tính">
          <BomOptionSelect ariaLabel="Cách tính" value={line.qty_basis} options={BOM_QTY_BASIS} disabled={disabled} onChange={(v) => onChange(uid, { qty_basis: v })} />
        </BomLazyCell>
      )
    case 'unit':
      return ctx.canUnits ? (
        <BomLazyCell eager={eager} ariaLabel="Đơn vị" text={line.unit_name} placeholder="Chọn…">
          <UnitSelect line={line} ctx={ctx} />
        </BomLazyCell>
      ) : (
        <span className="text-muted-foreground" title="Không đủ quyền chọn">{line.unit_name || (line.unit_id ? `#${line.unit_id}` : '—')}</span>
      )
    case 'loss':
      return <DecimalTextInput aria-label="Hao hụt %" onInvalidChange={(b) => ctx.onInvalid(`${uid}:loss`, b)} value={line.loss_pct} maxDecimals={DECIMAL_PLACES.lossPct} disabled={disabled} className="h-8 text-right" onChange={(v) => onChange(uid, { loss_pct: v })} />
    case 'supplied':
      return (
        <BomLazyCell eager={eager} ariaLabel="Bên lo" text={optionLabel(BOM_SUPPLIER, line.supplied_by)} placeholder="Bên lo">
          <BomOptionSelect ariaLabel="Bên lo" value={line.supplied_by} options={BOM_SUPPLIER} disabled={disabled} onChange={(v) => onChange(uid, { supplied_by: v })} />
        </BomLazyCell>
      )
    case 'density':
      return <DecimalTextInput aria-label="Tỷ trọng" onInvalidChange={(b) => ctx.onInvalid(`${uid}:density`, b)} value={line.density} maxDecimals={DECIMAL_PLACES.density} disabled={disabled} className="h-8 text-right" onChange={(v) => onChange(uid, { density: v })} />
    case 'same_as':
      if (line.line_role !== BOM_LINE_ROLE_CODE.INTERMEDIATE || line.component_id !== null) return <span className="text-muted-foreground">—</span>
      return (
        <BomLazyCell eager={eager} ariaLabel="Mã cùng ruột" text={line.same_as_label} placeholder="Chọn mã…">
          <BomComponentPicker
            ariaLabel="Mã cùng ruột" value={line.same_as_product_id} currentLabel={line.same_as_label} disabled={disabled}
            onPick={(p) => onChange(uid, { same_as_product_id: p?.id ?? null, same_as_label: p ? `${p.code} · ${p.name}` : '' })}
          />
        </BomLazyCell>
      )
    case 'note':
      return <Input aria-label="Ghi chú dòng" value={line.note} maxLength={255} disabled={disabled} className="h-8" onChange={(e) => onChange(uid, { note: e.target.value })} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} />
  }
}

/**
 * Một ô của dòng định mức. `memo`: gõ vào một dòng chỉ dựng lại ô của dòng đó (mảng đổi MỘT phần tử, `ctx` đứng yên), nên bảng 200 dòng
 * không dựng lại hết (phase 02 mục 4.18).
 */
export const BomLineCell = memo(BomLineCellBase)
