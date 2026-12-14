import { Factory } from 'lucide-react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { useEnableProcessorFlag } from '../hooks/use-processor-docs'
import type { Supplier } from '../types/supplier'

/**
 * Nút *Đánh dấu là nơi gia công* ở chi tiết nhà cung cấp (bao-CR-818, S2, S7).
 *
 * Cho người có `supplier_license.write` mà KHÔNG có `supplier.write` (phòng Sản xuất): người sửa được nhà cung cấp đã có ô
 * *Nơi gia công* trên biểu mẫu. Chỉ có nút BẬT: tắt cờ đổi định mức và nơi được phép của phần Sản phẩm nên phải đi biểu mẫu.
 */
export function ProcessorFlagButton({ supplier }: { supplier: Supplier }) {
  const { can } = usePermission()
  const enable = useEnableProcessorFlag(supplier.id)
  if (supplier.is_processor || !can('supplier_license', 'write') || can('supplier', 'write')) return null
  return (
    <Button type="button" variant="outline" size="sm" disabled={enable.isPending} onClick={() => enable.mutate()}>
      <Factory />
      Đánh dấu là nơi gia công
    </Button>
  )
}
