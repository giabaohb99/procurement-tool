import { MoreHorizontal, RotateCw } from 'lucide-react'
import type { ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { cn } from '@/shared/utils/cn'

/** Một hành động phụ: ở màn hẹp gom vào menu ba chấm để header vẫn đúng một hàng. */
export interface ProductTabMoreAction {
  key: string
  label: string
  disabled?: boolean
  onSelect: () => void
}

interface ProductTabHeaderProps {
  /** Tiêu đề / số tổng ở bên trái; quá dài thì xuống dòng, không đẩy nút xuống hàng. */
  title?: ReactNode
  /** Dòng phụ nhỏ, mờ, dưới tiêu đề (vd "gồm cả hàng chưa dùng được"). */
  subtitle?: ReactNode
  /** Có thì hiện nút làm mới vuông 32px (chỉ biểu tượng). */
  onRefresh?: () => void
  refreshing?: boolean
  /** Nút chính (đã bọc quyền), cao 32px — dùng `PRODUCT_TAB_PRIMARY_BUTTON_CLASS`. */
  actions?: ReactNode
  /** Hành động phụ, vào menu ba chấm. Rỗng thì không vẽ nút ba chấm. */
  moreActions?: ProductTabMoreAction[]
  /** Dải dưới header (vd ô tìm kiếm), vẫn dưới đường kẻ. */
  children?: ReactNode
  className?: string
}

/**
 * Header GỌN của tab chi tiết Sản phẩm ở khổ điện thoại (duoc-CR-836): MỘT hàng, tiêu đề / tóm tắt bên trái, cụm hành động bên phải
 * (làm mới vuông 32px, nút chính 32px, ba chấm cho nút phụ), đường kẻ mỏng dưới. Dùng làm `mobileToolbar` của `DataTable`
 * (chỉ hiện ở chế độ thẻ nên khổ rộng không đổi). Tab không phải bảng dùng hàng đầu của `ProductTabSection`.
 */
export function ProductTabHeader({ title, subtitle, onRefresh, refreshing, actions, moreActions, children, className }: ProductTabHeaderProps) {
  const hasActions = Boolean(onRefresh || actions || moreActions?.length)
  return (
    <div className={cn('space-y-1.5 border-b pb-2.5', className)} data-slot="product-tab-header">
      <div className="flex min-h-8 items-center justify-between gap-2">
        <div className="min-w-0 flex-1">
          {title && <div className="text-sm font-semibold leading-tight [overflow-wrap:anywhere]">{title}</div>}
        </div>
        {hasActions && (
          <div className="flex shrink-0 items-center gap-2">
            {onRefresh && (
              <Button type="button" size="icon-sm" variant="outline" title="Tải lại dữ liệu" aria-label="Tải lại dữ liệu" disabled={refreshing} onClick={onRefresh}>
                <RotateCw className={cn('size-3.5', refreshing && 'animate-spin')} />
              </Button>
            )}
            {moreActions && moreActions.length > 0 && (
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button type="button" size="icon-sm" variant="outline" title="Thêm thao tác" aria-label="Thêm thao tác">
                    <MoreHorizontal className="size-3.5" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                  {moreActions.map((a) => (
                    <DropdownMenuItem key={a.key} disabled={a.disabled} onSelect={a.onSelect}>
                      {a.label}
                    </DropdownMenuItem>
                  ))}
                </DropdownMenuContent>
              </DropdownMenu>
            )}
            {actions}
          </div>
        )}
      </div>
      {subtitle && <div className="text-xs leading-snug text-foreground/70 [overflow-wrap:anywhere]">{subtitle}</div>}
      {children}
    </div>
  )
}
