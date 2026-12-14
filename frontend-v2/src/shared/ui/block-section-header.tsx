import type { ElementType, ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'

/**
 * Tiêu đề một KHỐI của trang chi tiết dạng khối: icon `lucide` có màu + nhãn đậm, kẻ ngang tràn mép thẻ `Card p-5`.
 *
 * Cùng khuôn với `approval-seal/components/seal-section-header.tsx` (sổ `/ui` C-03): người dùng chốt ngày 07/12/2026 lấy
 * trang Duyệt dấu làm mẫu cho trang chi tiết bày theo khối, nên khuôn được đưa ra tầng dùng chung để mọi màn dùng một bản.
 *
 * ⚠️ Đứng cạnh thẻ **Trao đổi** / **Lịch sử thao tác** ở cột phải thì đường kẻ dưới tiêu đề phải NẰM NGANG nhau (sổ `/ui`
 * C-09, 08/12/2026): cùng mép trên 16px (`Card p-5` + `-mt-1`), cùng cao tối thiểu `min-h-9`, hàng chữ cao 24px (`min-h-6`), cùng `pb-3` tới
 * đường kẻ, chữ `text-base`, icon `size-4` — đúng số đo của `CardHeader` trong `document-comments.tsx` (`Card py-4`). Đổi một bên thì đổi
 * cả hai.
 */
export function BlockSectionHeader({
  icon: Icon,
  title,
  iconColor = 'text-primary',
  extra,
}: {
  icon: ElementType
  title: string
  iconColor?: string
  extra?: ReactNode
}) {
  return (
    <div className="-mx-5 -mt-1 flex min-h-9 items-center justify-between gap-3 border-b px-5 pb-3">
      <div className="flex min-h-6 items-center gap-2 text-base font-semibold leading-none text-navy dark:text-foreground">
        <Icon className={cn('size-4 shrink-0', iconColor)} aria-hidden="true" />
        <span>{title}</span>
      </div>
      {extra && <div className="flex items-center gap-2 text-xs text-muted-foreground">{extra}</div>}
    </div>
  )
}
