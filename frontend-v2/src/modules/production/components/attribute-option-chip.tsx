import { Eye, GitMerge, Pencil, Power, Trash2 } from 'lucide-react'

import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { cn } from '@/shared/utils/cn'
import type { AttributeOption } from '../types/attribute'

interface AttributeOptionChipProps {
  option: AttributeOption
  /** Mở danh sách mã đang dùng lựa chọn này. */
  onOpen: () => void
  /** Có `product.approve`: hiện các việc sửa. */
  canManage: boolean
  onRename: () => void
  onMerge: () => void
  onToggle: () => void
  onRemove: () => void
}

/** Một lựa chọn dạng thẻ bấm: tên kèm số mã, bấm vào ra mọi việc làm được. *Xóa* chỉ mở khi chưa mã nào dùng (máy chủ cũng chặn). */
export function AttributeOptionChip({ option, onOpen, canManage, onRename, onMerge, onToggle, onRemove }: AttributeOptionChipProps) {
  const count = option.product_count ?? 0
  const countText = count.toLocaleString('vi-VN')
  return (
    <DropdownMenu>
      <DropdownMenuTrigger
        aria-label={`${option.label}, ${countText} mã${option.is_active ? '' : ', đã ngưng'}`}
        className={cn(
          'inline-flex min-h-9 max-w-full cursor-pointer items-center gap-2 rounded-lg border bg-background px-3 py-1.5 text-left text-sm transition-colors',
          'hover:border-primary hover:text-primary data-[state=open]:border-primary data-[state=open]:bg-primary/5 data-[state=open]:text-primary',
          !option.is_active && 'border-dashed text-muted-foreground line-through',
        )}
      >
        <span className="min-w-0 break-words">{option.label}</span>
        <span className="shrink-0 text-xs text-muted-foreground tabular-nums">{countText}</span>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start">
        <DropdownMenuItem disabled={count === 0} onSelect={onOpen}><Eye />{count > 0 ? `Xem ${countText} mã đang dùng` : 'Chưa mã nào dùng'}</DropdownMenuItem>
        {canManage && (
          <>
            <DropdownMenuItem onSelect={onRename}><Pencil />Đổi tên</DropdownMenuItem>
            <DropdownMenuItem onSelect={onMerge}><GitMerge />Gộp vào lựa chọn khác</DropdownMenuItem>
            <DropdownMenuItem onSelect={onToggle}><Power />{option.is_active ? 'Ngưng dùng' : 'Dùng lại'}</DropdownMenuItem>
            {count === 0 && <DropdownMenuItem variant="destructive" onSelect={onRemove}><Trash2 />Xóa</DropdownMenuItem>}
          </>
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
