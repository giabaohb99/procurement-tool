import { Eye, FilePlus2, MoreHorizontal, Unlink } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'

interface ProductLegalRowMenuProps {
  /** Tên kèm bên được dùng tên, để phân biệt các dòng trùng tên. */
  label: string
  href: string
  /** Chỉ có khi pháp lý chưa có hồ sơ và người xem được tạo. */
  onAddRecord?: () => void
  onRemove?: () => void
}

/** Menu ba chấm trên từng dòng của bảng *Pháp lý đang gắn* ở trang mã. */
export function ProductLegalRowMenu({ label, href, onAddRecord, onRemove }: ProductLegalRowMenuProps) {
  const navigate = useNavigate()
  return (
    //  Menu vẽ ra ngoài bảng nhưng sự kiện React vẫn nổi lên dòng: không chặn thì bấm mục nào cũng mở trang pháp lý.
    <span onClick={(e) => e.stopPropagation()} onKeyDown={(e) => e.stopPropagation()}>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button type="button" size="icon-sm" variant="ghost" aria-label={`Thao tác pháp lý ${label}`} title="Thao tác">
            <MoreHorizontal className="size-4" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuItem onSelect={() => void navigate(href)}>
            <Eye /> Xem chi tiết
          </DropdownMenuItem>
          {onAddRecord && (
            <DropdownMenuItem onSelect={onAddRecord}>
              <FilePlus2 /> Thêm hồ sơ
            </DropdownMenuItem>
          )}
          {onRemove && (
            <>
              <DropdownMenuSeparator />
              <DropdownMenuItem variant="destructive" onSelect={onRemove}>
                <Unlink /> Bỏ khỏi mã
              </DropdownMenuItem>
            </>
          )}
        </DropdownMenuContent>
      </DropdownMenu>
    </span>
  )
}
