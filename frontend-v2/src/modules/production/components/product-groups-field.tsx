import { useController, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { useProductGroupCatalog } from '../hooks/use-product-status'

/**
 * Ô **Nhóm VTHH** chọn nhiều (mẫu MISA). Nhóm ngưng dùng không hiện trong danh sách chọn mới, nhưng nhóm đã gắn từ trước
 * vẫn giữ và vẫn hiện tên — máy chủ cũng giữ nó (`set_groups`), chỉ chặn GẮN MỚI nhóm ngưng.
 */
export function ProductGroupsField({
  control,
  name,
  disabled,
}: {
  control: Control<CrudRecord>
  name: string
  disabled: boolean
}) {
  const { field } = useController({ control, name })
  const { data: groups = [] } = useProductGroupCatalog()
  const value = Array.isArray(field.value) ? (field.value as number[]) : []
  const options = groups
    .filter((g) => g.is_active || value.includes(g.id))
    .map((g) => ({ id: g.id, label: g.name, hint: g.is_active ? g.code : `${g.code} · ngưng dùng` }))

  return (
    <MultiPicker
      value={value}
      onChange={(ids) => field.onChange(ids)}
      options={options}
      placeholder="Chọn Nhóm VTHH"
      searchPlaceholder="Tìm nhóm..."
      emptyMessage="Chưa có nhóm. Khai ở Cấu hình mã hàng > Nhóm VTHH."
      chipsInTrigger
      disabled={disabled}
    />
  )
}
