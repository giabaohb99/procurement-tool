import type { ElementType, ReactNode } from 'react'

import { useCardCollapse } from '@/shared/hooks/use-card-collapse'
import { Card } from '@/shared/ui/card'
import { CardCollapseToggle } from '@/shared/ui/card-collapse'
import { cn } from '@/shared/utils/cn'
import { SealSectionHeader } from './seal-section-header'

interface SealCollapsibleCardProps {
  icon: ElementType
  title: string
  iconColor?: string
  /** Chữ phụ góc phải tiêu đề (vd "1 công ty"). */
  extra?: ReactNode
  className?: string
  children: ReactNode
}

/**
 * Thẻ của trang chi tiết Duyệt dấu, GẬP / MỞ được (duoc-CR-806, 10/12/2026 — người dùng xin
 * "accordion để rút gọn cho dễ nhìn", nhất là trên điện thoại).
 *
 * Đi đúng cơ chế dùng chung của duoc-CR-772 / 780: trang bọc `CardCollapseScope`, thẻ gọi
 * `useCardCollapse(title)` — nằm trong phạm vi thì có nút chevron và nhớ trạng thái theo
 * `<phạm vi>.<tiêu đề>`; ngoài phạm vi (vd đang sửa phiếu) thì luôn mở, không có nút. Cùng cơ chế
 * nên ba thẻ dùng chung trên cùng trang (Chứng từ, Trao đổi, Lịch sử thao tác) gập y hệt.
 *
 * Gập thì bỏ luôn đường kẻ dưới tiêu đề: thẻ còn mỗi một hàng, kẻ thêm một vạch là thừa.
 */
export function SealCollapsibleCard({
  icon,
  title,
  iconColor,
  extra,
  className,
  children,
}: SealCollapsibleCardProps) {
  const collapse = useCardCollapse(title)
  return (
    <Card className={cn('flex flex-col gap-4 p-5', className, !collapse.open && 'gap-0 pb-4')}>
      <SealSectionHeader
        icon={icon}
        title={title}
        iconColor={iconColor}
        bordered={collapse.open}
        extra={
          extra || collapse.collapsible ? (
            <>
              {extra}
              {collapse.collapsible && (
                <CardCollapseToggle title={title} open={collapse.open} onToggle={collapse.toggle} />
              )}
            </>
          ) : undefined
        }
      />
      {collapse.open && children}
    </Card>
  )
}
