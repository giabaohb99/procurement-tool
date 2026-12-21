import { useController, useWatch, type Control } from 'react-hook-form'

import { useCrudSourceOptions, withCurrentValue, type CrudRecord } from '@/shared/crud'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect } from '@/shared/ui/search-select'
import { filterItemGroupOptions, ITEM_GROUP_LABEL } from '../utils/item-group-options'

const ITEM_GROUP_SOURCE = { url: '/api/item-groups', valueKey: 'name', labelKey: 'name' }

interface ProductItemGroupFieldProps {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}

/**
 * Ô Phân loại hàng của biểu mẫu Sản phẩm (bao-CR-810, N4): danh sách lọc theo Loại mã đang chọn và bỏ hai mục *sẵn kho ncc*
 * (`utils/item-group-options.ts`). Giá trị đang lưu nằm ngoài danh sách đã lọc vẫn hiện đúng (`withCurrentValue`), nên mở mã cũ
 * không mất phân loại. Giá trị là TÊN phân loại như ô cũ; máy chủ tự đổi tên sang `item_group_id`.
 */
export function ProductItemGroupField({ control, name, disabled }: ProductItemGroupFieldProps) {
  const itemRole = useWatch({ control, name: 'item_role' })
  const { field } = useController({ control, name })
  const { data: options = [], isLoading } = useCrudSourceOptions(ITEM_GROUP_SOURCE)
  const value = String(field.value ?? '')

  return (
    <div className="space-y-1.5">
      <div className="flex min-h-5 items-center">
        <Label htmlFor={name}>{ITEM_GROUP_LABEL}</Label>
      </div>
      {disabled ? (
        <ReadOnlyValue>{value}</ReadOnlyValue>
      ) : (
        <SearchSelect
          id={name}
          value={value}
          onChange={field.onChange}
          options={withCurrentValue(filterItemGroupOptions(options, itemRole), value).map((option) => ({
            value: String(option.value),
            label: option.label,
          }))}
          placeholder="Chọn phân loại hàng"
          searchPlaceholder="Tìm phân loại hàng…"
          emptyMessage={isLoading ? 'Đang tải…' : 'Không có phân loại hợp với loại mã này.'}
          clearable
          disabled={isLoading}
        />
      )}
      {!disabled && (
        <p className="text-xs text-muted-foreground">
          Danh sách lọc theo Loại mã: Nguyên liệu chỉ hiện các nhóm NL, Vật tư bao bì không hiện nhóm NL.
        </p>
      )}
    </div>
  )
}
