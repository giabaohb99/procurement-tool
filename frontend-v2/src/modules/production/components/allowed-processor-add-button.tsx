import { Plus } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { AllowedProcessorAddDialog } from './allowed-processor-add-dialog'

/** Nút *Thêm* của màn *Nơi gia công được phép* kèm hộp nhập. Ghi vào phạm vi hồ sơ nên cần đủ quyền xem và sửa tên pháp lý. */
export function AllowedProcessorAddButton() {
  const { can } = usePermission()
  const [open, setOpen] = useState(false)
  if (!can('legal_name', 'read') || !can('legal_name', 'write')) return null
  return (
    <>
      <Button type="button" className="h-9 shrink-0" onClick={() => setOpen(true)}><Plus />Thêm</Button>
      {open && <AllowedProcessorAddDialog onClose={() => setOpen(false)} />}
    </>
  )
}
