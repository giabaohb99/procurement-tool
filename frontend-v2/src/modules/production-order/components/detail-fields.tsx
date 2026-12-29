import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'

/** Giá trị chỉ xem; trống thì ghi chữ mờ (plan điều 60): để trắng thì người xem không biết là chưa ghi hay chưa tải. */
export function ValueOrEmpty({ children, emptyText = 'Chưa ghi' }: { children?: ReactNode; emptyText?: string }) {
  const empty = children === null || children === undefined || children === false || children === ''
  return empty ? <span className="font-normal text-muted-foreground">{emptyText}</span> : children
}

/** Một nhóm ô có tiêu đề trong popup dòng. */
export function FieldGroup({ title, children, className }: { title: string; children: ReactNode; className?: string }) {
  return (
    <section aria-label={title} className="space-y-2">
      <h3 className="border-b pb-1 text-sm font-semibold">{title}</h3>
      <div className={cn('grid gap-x-4 gap-y-3 sm:grid-cols-2', className)}>{children}</div>
    </section>
  )
}

/**
 * Ô chỉ đọc dạng CHỮ THƯỜNG, không khung xám (plan điều 60): dùng cho số lấy từ danh mục hoặc máy tính ra, để người dùng
 * thấy ngay ô nào gõ được. Trống thì ghi *Chưa ghi*; số máy tính ra thì truyền `emptyText` *Chưa có*.
 */
export function PlainField({
  label,
  children,
  emptyText,
  full,
  multiline,
}: {
  label: string
  children?: ReactNode
  emptyText?: string
  full?: boolean
  multiline?: boolean
}) {
  return (
    <div className={cn('min-w-0 space-y-0.5', full && 'col-span-full')}>
      <p className="text-xs text-muted-foreground">{label}</p>
      <div className={cn('text-sm font-medium break-words', multiline && 'whitespace-pre-wrap')}>
        <ValueOrEmpty emptyText={emptyText}>{children}</ValueOrEmpty>
      </div>
    </div>
  )
}
