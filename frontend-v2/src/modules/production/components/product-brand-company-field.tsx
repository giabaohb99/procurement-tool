import { useController, type Control } from 'react-hook-form'
import { useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { useCrudDetail, useCrudList, type CrudRecord } from '@/shared/crud'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import type { ProductBrand } from '../types/product-brand'

interface CompanySelectProps {
  id: string
  value: number | null
  /** Tên máy chủ trả kèm bản ghi: dùng khi công ty đang lưu nằm ngoài phạm vi người xem được chọn. */
  storedName: string
  onChange: (value: number | null) => void
}

/** Tách riêng để chỉ gọi danh mục công ty khi người dùng có `company.read`. */
function CompanySelect({ id, value, storedName, onChange }: CompanySelectProps) {
  const { data } = useCrudList<{ id: number; code: string; name: string }>('/api/companies', { page_size: 200 })
  const options = (data?.items ?? []).map((c) => ({ value: String(c.id), label: c.name, hint: c.code }))
  const current = value ? String(value) : ''
  if (current && !options.some((o) => o.value === current)) options.push({ value: current, label: storedName || current, hint: '' })
  return (
    <SearchSelect
      id={id}
      value={current}
      onChange={(next) => onChange(next ? Number(next) : null)}
      options={options}
      clearable
      placeholder="Chưa chọn"
      searchPlaceholder="Tìm công ty…"
    />
  )
}

interface ProductBrandCompanyFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

/** Ô *Công ty mặc định* của thương hiệu hàng hóa (duoc-CR-915). Người thiếu `company.read` chỉ xem tên, không gọi danh mục công ty. */
export function ProductBrandCompanyField({ control, name, disabled }: ProductBrandCompanyFieldProps) {
  const { field } = useController({ control, name })
  const { can } = usePermission()
  const { id } = useParams()
  //  Trang chi tiết đã nạp bản ghi này (cùng khóa đệm); hộp Thêm không có `id` nên không gọi.
  const { data: brand } = useCrudDetail<ProductBrand>('/api/product-brands', id)
  const value = field.value ? Number(field.value) : null
  const storedName = value && value === brand?.default_company_id ? (brand.default_company_name ?? '') : ''
  return (
    <div className="space-y-1.5">
      <Label htmlFor={name} className="min-h-5">Công ty mặc định</Label>
      {disabled || !can('company', 'read') ? (
        <ReadOnlyValue>{storedName}</ReadOnlyValue>
      ) : (
        <CompanySelect id={name} value={value} storedName={storedName} onChange={field.onChange} />
      )}
      <p className="text-xs text-muted-foreground">Khi nạp tồn ban đầu, hàng của thương hiệu này được ghi cho công ty đã chọn. Không bắt buộc.</p>
    </div>
  )
}
