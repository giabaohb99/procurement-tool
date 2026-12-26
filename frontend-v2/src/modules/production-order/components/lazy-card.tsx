import type { LucideIcon } from 'lucide-react'
import { useRef, type ReactNode } from 'react'

import { useCardCollapse } from '@/shared/hooks/use-card-collapse'
import { CardCollapseToggle } from '@/shared/ui/card-collapse'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'

interface LazyCardProps {
  title: string
  icon?: LucideIcon
  /** Số nhỏ cạnh tiêu đề (số dòng, số tệp); vẫn hiện khi thẻ gập. */
  count?: number | null
  actions?: ReactNode
  /**
   * Thân thẻ dạng HÀM: chỉ gọi khi thẻ mở lần đầu, nên câu gọi dữ liệu nằm trong thân chỉ chạy khi người
   * dùng mở (thiết kế màn hình mục 6, tải riêng từng thẻ). Mở rồi thì giữ, gập lại không gọi lại.
   */
  children: () => ReactNode
  className?: string
  contentClassName?: string
}

/**
 * Khung thẻ tải riêng của trang chi tiết Yêu cầu và Đơn hàng sản xuất. Đặt trong `CardCollapseScope` thì gập
 * được và nhớ trạng thái; ngoài phạm vi luôn mở. Khung giống `FormCard` (tiêu đề, vạch đứt, nút gập).
 */
export function LazyCard({ title, icon: Icon, count, actions, children, className, contentClassName }: LazyCardProps) {
  const collapse = useCardCollapse(title)
  const opened = useRef(false)
  if (collapse.open) opened.current = true
  return (
    <Card className={cn('gap-4 py-4', className)}>
      <CardHeader className={cn('flex min-h-9 flex-row items-center gap-2.5 px-4', collapse.open && 'border-b border-dashed pb-3!')}>
        {Icon && <Icon className="size-4.5 shrink-0 text-muted-foreground" />}
        <CardTitle className="text-base text-navy dark:text-foreground">{title}</CardTitle>
        {count != null && <span className="rounded-full bg-muted px-2 text-xs tabular-nums text-muted-foreground">{count}</span>}
        {(actions || collapse.collapsible) && (
          <div className="ml-auto flex items-center gap-2">
            {collapse.open && actions}
            {collapse.collapsible && <CardCollapseToggle title={title} open={collapse.open} onToggle={collapse.toggle} />}
          </div>
        )}
      </CardHeader>
      {opened.current && (
        <CardContent className={cn('px-4', contentClassName)} hidden={!collapse.open}>
          {children()}
        </CardContent>
      )}
    </Card>
  )
}

/** Khung đang tải trong thân thẻ: vài vạch xám bằng chiều cao dòng thật. */
export function CardBodySkeleton({ rows = 3 }: { rows?: number }) {
  return (
    <div className="space-y-2" aria-busy="true" aria-label="Đang tải">
      {Array.from({ length: rows }, (_, i) => (
        <Skeleton key={i} className="h-5 w-full" />
      ))}
    </div>
  )
}

/** Câu rỗng trong thân thẻ. */
export function CardEmpty({ children }: { children: ReactNode }) {
  return <p className="py-2 text-sm text-muted-foreground">{children}</p>
}
