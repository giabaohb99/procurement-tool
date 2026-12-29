import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'
import type { AutoSave } from '../hooks/use-auto-save'

/** Giá trị chỉ xem; trống thì ghi chữ mờ (plan điều 60): để trắng thì người xem không biết là chưa ghi hay chưa tải. */
export function ValueOrEmpty({ children, emptyText = 'Chưa ghi' }: { children?: ReactNode; emptyText?: string }) {
  const empty = children === null || children === undefined || children === false || children === ''
  return empty ? <span className="font-normal text-muted-foreground">{emptyText}</span> : children
}

/** Một nhóm ô có tiêu đề trong popup dòng. */
export function FieldGroup({
  title,
  aside,
  children,
  className,
}: {
  title: string
  /** Chữ nhỏ bên phải tiêu đề, ví dụ *Chỉ xem, sửa ở danh mục Sản phẩm*. */
  aside?: ReactNode
  children: ReactNode
  className?: string
}) {
  return (
    <section aria-label={title} className="space-y-2">
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 border-b pb-1">
        <h3 className="text-sm font-semibold">{title}</h3>
        {aside && <span className="text-xs text-muted-foreground">{aside}</span>}
      </div>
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
      <p data-slot="label" className="text-xs text-muted-foreground">
        {label}
      </p>
      <div className={cn('text-sm font-medium break-words', multiline && 'whitespace-pre-wrap')}>
        <ValueOrEmpty emptyText={emptyText}>{children}</ValueOrEmpty>
      </div>
    </div>
  )
}

type SaveState = Pick<AutoSave<unknown>, 'failed' | 'retry'>

/**
 * Đơn đã gửi thì trang không còn nút Lưu; ô nào sửa được phải nói rõ là tự lưu khi rời ô (A1 chốt L30). Lưu hỏng thì đổi
 * thành *Chưa lưu được* kèm *Thử lại*, đứng yên tới khi lưu xong.
 */
export function AutoSaveMark({ state }: { state?: SaveState }) {
  if (!state?.failed) return <span className="text-xs font-normal text-muted-foreground">Tự lưu</span>
  return (
    <span className="text-xs font-semibold text-destructive">
      Chưa lưu được
      <button type="button" className="ml-1.5 underline underline-offset-2" onClick={state.retry}>
        Thử lại
      </button>
    </span>
  )
}

/** Câu nói vì sao chưa lưu được, nằm dưới ô. */
export function AutoSaveError({ state }: { state: SaveState }) {
  return state.failed && (
    <p role="alert" className="mt-1 text-xs whitespace-normal text-destructive">
      {state.failed.text}
    </p>
  )
}
