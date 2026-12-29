import { Copy, MoreHorizontal, Pencil, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { useWasteSetMutations } from '../hooks/use-waste-sets'
import type { WasteSet } from '../types/bom-waste'
import { toastOnError } from '../utils/toast-on-error'
import { WasteSetNameDialog } from './waste-set-name-dialog'

interface WasteSetMenuProps {
  set: WasteSet
  onDuplicated?: (id: number) => void
  onRemoved?: () => void
  className?: string
}

/** Menu ba chấm của một bộ hao hụt, dùng ở danh sách và ở đầu trang bộ: sửa tên, nhân bản, xóa. */
export function WasteSetMenu({ set, onDuplicated, onRemoved, className }: WasteSetMenuProps) {
  const { duplicate, remove } = useWasteSetMutations()
  const [isRenaming, setIsRenaming] = useState(false)
  const handleDuplicate = () =>
    toastOnError(async () => {
      const copy = await duplicate.mutateAsync(set.id)
      toast.success(`Đã nhân bản thành ${copy.name}`)
      onDuplicated?.(copy.id)
    })
  const handleRemove = async () => {
    if (!(await confirm({ title: 'Xóa bộ hao hụt', message: `Xóa ${set.name}? Các định mức đã dùng bộ này giữ nguyên.`, confirmLabel: 'Xóa' }))) return
    if (!(await toastOnError(() => remove.mutateAsync(set.id)))) return
    toast.success(`Đã xóa bộ ${set.name}`)
    onRemoved?.()
  }
  return (
    //  Menu và hộp thoại vẽ ra ngoài bảng nhưng sự kiện React vẫn nổi lên dòng: không chặn thì bấm mục nào cũng mở trang bộ.
    <span onClick={(e) => e.stopPropagation()} onKeyDown={(e) => e.stopPropagation()}>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button type="button" size="icon-sm" variant="ghost" className={className} aria-label={`Thao tác bộ ${set.name}`} title="Thao tác">
            <MoreHorizontal className="size-4" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuItem onSelect={() => setIsRenaming(true)}><Pencil /> Sửa tên</DropdownMenuItem>
          <DropdownMenuItem onSelect={() => void handleDuplicate()}><Copy /> Nhân bản</DropdownMenuItem>
          <DropdownMenuSeparator />
          <DropdownMenuItem variant="destructive" onSelect={() => void handleRemove()}><Trash2 /> Xóa</DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>
      {isRenaming && <WasteSetNameDialog set={set} onClose={() => setIsRenaming(false)} />}
    </span>
  )
}
