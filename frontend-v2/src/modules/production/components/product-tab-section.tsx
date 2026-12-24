import type { ReactNode } from 'react'

import { useInCrudSection } from '@/shared/crud/crud-section-context'
import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'

interface ProductTabSectionProps {
  /** Tiêu đề phần (chữ `text-sm font-semibold`); bỏ trống khi tên tab đã nói đủ. */
  title?: ReactNode
  /** Thay cả khối tiêu đề + chú thích bằng nội dung riêng (vd dải chip chọn bản của tab Định mức); vẫn nằm bên TRÁI, cạnh cụm nút. */
  lead?: ReactNode
  /** Dòng chú thích nhỏ dưới tiêu đề. */
  description?: ReactNode
  /** Nút hành động của tab, gom ở MÉP PHẢI hàng đầu (nút chính đứng cuối cùng). Khổ rộng hẹp thì cả cụm xuống hàng riêng; ở điện thoại (< md) luôn MỘT hàng không xuống dòng, có đường kẻ mỏng dưới (duoc-CR-836). */
  actions?: ReactNode
  className?: string
  children: ReactNode
}

/**
 * Khung CHUNG của mọi tab trên chi tiết mã Sản phẩm (duoc-CR-827, anh Được: "dùng chung MỘT style UI"): một `Card` `p-4` như bảng
 * danh sách của mọi phân hệ (`docs/ui/table.md` mục 2). Hai kiểu thân:
 * - **Tab bảng** (Lịch sử mua hàng, Tồn kho, Mã nhà cung cấp): đặt `DataTable` thẳng vào thân, KHÔNG dùng hàng đầu của khung. Tiêu đề / số
 *   tổng vào `toolbar`, nút hành động chính (Thêm, Duyệt, Mở màn…) vào `toolbarEnd` của bảng, để mọi thứ cùng MỘT hàng với Tải lại và Cột
 *   (bảng luôn tự vẽ hàng đó, thêm hàng đầu của khung là ra hai hàng lệch nhau).
 * - **Tab không phải bảng** (Định mức, Pháp lý, Lịch sử thay đổi): dùng hàng đầu của khung, tiêu đề (hoặc `lead`) bên trái, cụm nút bên phải.
 * Không có tiêu đề, `lead`, mô tả lẫn nút thì không vẽ hàng đầu.
 */
export function ProductTabSection({ title, lead, description, actions, className, children }: ProductTabSectionProps) {
  //  Nằm trong thẻ gập của trang mã (duoc-CR-897) thì thẻ đã có khung và tên: bỏ cả hai ở đây.
  const inSection = useInCrudSection()
  const shownTitle = inSection ? undefined : title
  const hasHeader = Boolean(shownTitle || lead || description || actions)
  const Frame = inSection ? 'div' : Card
  return (
    <Frame className={cn(inSection ? 'flex flex-col gap-4 max-md:gap-3' : 'gap-4 p-4 max-md:gap-3', className)}>
      {hasHeader && (
        <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2 max-md:min-h-8 max-md:flex-nowrap max-md:gap-x-2 max-md:border-b max-md:pb-2.5">
          {lead && <div className="min-w-0 flex-1 basis-0">{lead}</div>}
          {!lead && (shownTitle || description) && (
            <div className="min-w-0 flex-[1_1_16rem] space-y-0.5 max-md:flex-1 max-md:basis-0">
              {shownTitle && <h3 className="flex items-center gap-2 text-sm font-semibold [overflow-wrap:anywhere]">{shownTitle}</h3>}
              {description && <p className="text-xs text-muted-foreground">{description}</p>}
            </div>
          )}
          {actions && <div className="ml-auto flex flex-wrap items-center justify-end gap-2 max-md:shrink-0 max-md:flex-nowrap">{actions}</div>}
        </div>
      )}
      {children}
    </Frame>
  )
}

/**
 * Câu báo trạng thái của tab (thiếu quyền, đang tải, rỗng, lỗi): cùng cỡ chữ, cùng đệm, canh giữa. Bảng đã có trạng thái riêng
 * (`DataTable`: khung xương, `emptyMessage`) thì không dùng; chỉ cho tab không phải bảng.
 */
export function ProductTabMessage({ tone = 'muted', children }: { tone?: 'muted' | 'error'; children: ReactNode }) {
  return <div className={cn('py-8 text-center text-sm', tone === 'error' ? 'text-destructive' : 'text-muted-foreground')}>{children}</div>
}
