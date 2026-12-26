import { useController, type Control } from 'react-hook-form'

import { usePermission } from '@/core/authorization/use-permission'
import { useCrudSourceOptions, withCurrentValue, type CrudRecord } from '@/shared/crud'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'

const ORDER_DEPT_SOURCE = { url: '/api/brands', valueKey: 'code', labelKey: 'department' }

interface ProductBrandOrderDeptFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

/**
 * Ô *Bộ phận đặt hàng* của thương hiệu hàng hóa: chọn từ danh mục bộ phận đặt hàng của Thu mua, lưu MÃ (duoc-CR-915).
 * Danh mục đó gác khóa `brand` riêng: người thiếu `brand.read` chỉ xem mã đang có, không dựng ô chọn rỗng.
 */
export function ProductBrandOrderDeptField({ control, name, disabled }: ProductBrandOrderDeptFieldProps) {
  const { field } = useController({ control, name })
  const { can } = usePermission()
  const canPick = can('brand', 'read')
  const { data: departments = [] } = useCrudSourceOptions(canPick ? ORDER_DEPT_SOURCE : undefined)
  const value = String(field.value ?? '')
  const options = withCurrentValue(departments, value).map((o) => ({ value: String(o.value), label: o.label, hint: o.label === String(o.value) ? undefined : String(o.value) }))
  return (
    <div className="space-y-1.5">
      <Label htmlFor={name} className="min-h-5">Bộ phận đặt hàng</Label>
      {disabled || !canPick ? (
        <ReadOnlyValue>{options.find((o) => o.value === value)?.label ?? value}</ReadOnlyValue>
      ) : (
        <SearchSelect id={name} value={value} onChange={field.onChange} options={options} clearable placeholder="Chưa chọn" searchPlaceholder="Tìm bộ phận…" />
      )}
      <p className="text-xs text-muted-foreground">Bộ phận bên Thu mua đặt hàng cho thương hiệu này. Không bắt buộc.</p>
    </div>
  )
}
