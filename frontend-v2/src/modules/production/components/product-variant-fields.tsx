import { Layers } from 'lucide-react'
import { useEffect } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'

import { usePermission } from '@/core/authorization/use-permission'
import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { CrudRecord } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import { useProductVariants } from '../hooks/use-product-variants'
import type { Attribute } from '../types/attribute'
import { isEmptyDraft } from '../utils/product-attribute-draft'
import { buildProductName } from '../utils/product-name-suggestion'
import { findVariantProblem, type VariantRow, type VariantState } from '../utils/product-variants'
import { ProductVariantTable } from './product-variant-table'
import { ProductVariantValues } from './product-variant-values'

const canSplit = (a: Attribute) => a.data_type === ATTRIBUTE_DATA_TYPE_CODE.CHOICE || a.data_type === ATTRIBUTE_DATA_TYPE_CODE.NUMBER

interface ProductVariantFieldsProps {
  control: Control<CrudRecord>
  name: string
  /** Báo bảng đang hiện cho trang, để lúc gửi đúng những gì người dùng nhìn thấy. */
  onRowsChange: (rows: VariantRow[]) => void
}

/**
 * Khai một lần ra nhiều mã (duoc-CR-888), như phần phân loại hàng ở trang bán hàng: chọn thuộc tính khác nhau, nhập các giá trị, máy ghép
 * ra bảng mã để xem và sửa. Mỗi dòng vẫn là một mã độc lập, không có mã cha.
 */
export function ProductVariantFields({ control, name, onRowsChange }: ProductVariantFieldsProps) {
  const { can } = usePermission()
  const state = (useWatch({ control, name }) ?? null) as VariantState | null
  const typedName = String(useWatch({ control, name: 'name' }) ?? '')
  const itemGroup = String(useWatch({ control, name: 'item_group' }) ?? '')
  const { attributes, units, groupSet, shared, rows, checks } = useProductVariants(control, state)
  const problem = state ? findVariantProblem(state, rows) : ''
  const { field, fieldState } = useController({ control, name, rules: { validate: () => problem || true } })
  useEffect(() => onRowsChange(rows))

  //  Thuộc tính của mã cần thêm quyền sửa; người chỉ có quyền tạo thì khai từng mã.
  if (!can('product', 'write')) return null
  const update = (patch: Partial<VariantState>) => state && field.onChange({ ...state, ...patch })

  if (!state) {
    return (
      <button type="button" onClick={() => field.onChange({ axes: [], baseName: typedName, edits: {}, removed: [] } satisfies VariantState)}
        className="flex w-full cursor-pointer items-center gap-3 rounded-lg border border-dashed px-3 py-2.5 text-left transition-colors hover:border-primary">
        <Layers className="size-5 shrink-0 text-primary" aria-hidden />
        <span className="min-w-0 text-sm"><span className="font-medium">Tạo nhiều mã một lượt</span> <span className="text-muted-foreground">khi hàng chỉ khác nhau màu, dung tích, kích cỡ…</span></span>
      </button>
    )
  }

  const splitIds = state.axes.map((axis) => axis.attributeId)
  //  Thẻ bấm sẵn: ô của phân loại, thêm ô đang có giá trị (mã nhân bản có khi mang phân loại không còn trong danh mục).
  const inGroup = [...groupSet, ...attributes.filter((a) => String(a.id) in shared && !groupSet.some((g) => g.id === a.id))].filter(canSplit)
  const others = attributes.filter((a) => canSplit(a) && !inGroup.some((g) => g.id === a.id))
  const shownPills = [...inGroup, ...others.filter((a) => splitIds.includes(a.id))]
  const toggleAxis = (attribute: Attribute) => {
    if (splitIds.includes(attribute.id)) return update({ axes: state.axes.filter((axis) => axis.attributeId !== attribute.id) })
    //  Ô chung đang có giá trị thì đem xuống làm giá trị đầu tiên, khỏi chọn lại.
    const current = shared[attribute.id]
    return update({ axes: [...state.axes, { attributeId: attribute.id, drafts: current && !isEmptyDraft(current) ? [current] : [] }] })
  }
  const needsBaseName = rows.length > 0 && buildProductName({ itemGroup, attributes, units, drafts: rows[0]?.drafts ?? {} }) === ''

  return (
    <section aria-label="Tạo nhiều mã một lượt" tabIndex={-1} ref={(element) => field.ref(element)} className="@container space-y-4 border-b pb-4 outline-none">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h3 className="text-sm font-semibold">Tạo nhiều mã một lượt</h3>
          <p className="text-xs text-muted-foreground">Các ô khác trên trang dùng chung cho mọi mã. Ảnh thêm sau ở từng mã.</p>
        </div>
        <Button type="button" variant="outline" size="sm" onClick={() => field.onChange(null)}>Về tạo một mã</Button>
      </div>

      <div className="space-y-1.5">
        <p className="text-sm font-medium">Các mã khác nhau ở</p>
        <div role="group" aria-label="Các mã khác nhau ở" className="flex flex-wrap items-center gap-1.5">
          {shownPills.map((a) => {
            const selected = splitIds.includes(a.id)
            return (
              <button key={a.id} type="button" aria-pressed={selected} onClick={() => toggleAxis(a)}
                className={cn('min-h-8 cursor-pointer rounded-lg border px-2.5 text-sm transition-colors hover:border-primary', selected && 'border-primary bg-primary/10 font-medium text-primary')}>
                {a.name}
              </button>
            )
          })}
          <SearchSelect size="sm" className="w-52" ariaLabel="Tìm thuộc tính khác để tách mã" value="" placeholder="Tìm thuộc tính khác…" searchPlaceholder="Gõ tên thuộc tính…"
            options={others.filter((a) => !splitIds.includes(a.id)).map((a) => ({ value: String(a.id), label: a.name }))}
            onChange={(id) => {
              const picked = others.find((a) => String(a.id) === id)
              if (picked) toggleAxis(picked)
            }} />
        </div>
      </div>

      {state.axes.length > 0 && (
        <div className="grid gap-3 @2xl:grid-cols-2">
          {state.axes.map((axis) => {
            const attribute = attributes.find((a) => a.id === axis.attributeId)
            return attribute && (
              <div key={axis.attributeId} role="group" aria-label={`Các giá trị của ${attribute.name}`} className="min-w-0 space-y-1.5">
                <p className="text-sm font-medium">{attribute.name}</p>
                <ProductVariantValues attribute={attribute} drafts={axis.drafts}
                  onChange={(drafts) => update({ axes: state.axes.map((a) => (a.attributeId === axis.attributeId ? { ...a, drafts } : a)) })} />
              </div>
            )
          })}
        </div>
      )}

      {needsBaseName && (
        <div className="space-y-1.5">
          <Label htmlFor="variant-base-name">Tên chung</Label>
          <Input id="variant-base-name" value={state.baseName} maxLength={200} placeholder="Ví dụ Nhãn IDA, máy tự thêm phần khác nhau vào sau" onChange={(e) => update({ baseName: e.target.value })} />
        </div>
      )}

      {rows.length > 0 && (
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-x-3 text-sm">
            <p className="font-medium">{rows.length} mã sẽ tạo</p>
            {state.removed.length > 0 && <Button type="button" variant="link" size="sm" className="h-auto p-0" onClick={() => update({ removed: [] })}>Lấy lại dòng đã bỏ</Button>}
          </div>
          <ProductVariantTable rows={rows} checks={checks} onRemove={(key) => update({ removed: [...state.removed, key] })}
            onEdit={(key, patch) => update({ edits: { ...state.edits, [key]: { ...state.edits[key], ...patch } } })} />
        </div>
      )}
      {fieldState.error && problem && <p className="text-sm text-destructive" role="alert">{problem}</p>}
    </section>
  )
}
