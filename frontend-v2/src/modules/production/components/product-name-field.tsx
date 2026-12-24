import { useEffect, useRef } from 'react'
import { useController, useWatch, type Control } from 'react-hook-form'

import { useCrudSourceOptions, type CrudRecord } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { RequiredMark } from '@/shared/ui/required-mark'
import { useAttributes, useAttributeUnits } from '../hooks/use-attributes'
import { ATTRIBUTE_DRAFT_FIELD, type AttributeDraftMap } from '../utils/product-attribute-draft'
import { buildProductName } from '../utils/product-name-suggestion'

const BRAND_SOURCE = { url: '/api/product-brands' }

/**
 * Ô Tên hàng của trang Thêm (duoc-CR-887): tên tự ghép theo thuộc tính. Ô còn trống hoặc đang giữ đúng tên máy ghép thì tên chạy theo; người
 * dùng đã tự gõ thì không ghi đè, chỉ hiện gợi ý kèm nút *Dùng tên này*.
 */
export function ProductNameField({ control, name }: { control: Control<CrudRecord>; name: string }) {
  const { field, fieldState } = useController({ control, name, rules: { validate: (v) => String(v ?? '').trim() !== '' || 'Tên hàng là bắt buộc' } })
  const itemGroup = String(useWatch({ control, name: 'item_group' }) ?? '')
  const brandId = String(useWatch({ control, name: 'brand_id' }) ?? '')
  const drafts = (useWatch({ control, name: ATTRIBUTE_DRAFT_FIELD }) ?? {}) as AttributeDraftMap
  const { data: attributes = [] } = useAttributes({ is_active: true })
  const { data: units = [] } = useAttributeUnits()
  const { data: brands = [] } = useCrudSourceOptions(BRAND_SOURCE)
  const brandName = brands.find((b) => String(b.value) === brandId)?.label
  const suggested = buildProductName({ itemGroup, attributes, drafts, units, brandName })
  const value = String(field.value ?? '')

  //  Tên máy ghép lần trước. Chỉ xét khi tên ghép ĐỔI: người dùng xóa trắng ô để tự gõ thì không bị điền lại ngay.
  const previous = useRef('')
  const { onChange } = field
  useEffect(() => {
    if (suggested === previous.current) return
    if (value === '' || value === previous.current) onChange(suggested)
    previous.current = suggested
  }, [suggested, value, onChange])

  return (
    <div className="space-y-1.5">
      <div className="flex min-h-5 items-center"><Label htmlFor={name}>Tên hàng<RequiredMark hint="Bắt buộc" /></Label></div>
      <Input id={name} ref={(element) => field.ref(element)} name={name} value={value} maxLength={255} placeholder="Nhập thuộc tính để máy ghép tên, hoặc tự gõ"
        aria-invalid={Boolean(fieldState.error)} autoComplete="off" onChange={(e) => onChange(e.target.value)} onBlur={field.onBlur} />
      {suggested && suggested !== value && (
        <p className="text-xs text-muted-foreground">
          Gợi ý: <span className="font-semibold break-words text-foreground">{suggested}</span>{' '}
          <Button type="button" variant="link" size="sm" className="h-auto p-0 text-xs" onClick={() => onChange(suggested)}>Dùng tên này</Button>
        </p>
      )}
      {fieldState.error && <p className="text-xs text-destructive" role="alert">{fieldState.error.message}</p>}
    </div>
  )
}
