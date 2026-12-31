import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'
import type { AutoSave } from '../hooks/use-auto-save'

/** Giá trị chỉ xem; trống thì ghi chữ mờ (plan điều 60): để trắng thì người xem không biết là chưa ghi hay chưa tải. */
export function ValueOrEmpty({ children, emptyText = 'Chưa ghi' }: { children?: ReactNode; emptyText?: string }) {
  const empty = children === null || children === undefined || children === false || children === ''
  return empty ? <span className="font-normal text-muted-foreground">{emptyText}</span> : children
}

/**
 * Mọi ô trong một nhóm cao bằng nhau: ô nhập nhỏ của bảng (đơn giá, ngày) đặt vào đây thì cao 36, canh trái như ô thường; nhóm
 * toàn ô chỉ xem thì các khung cùng hàng kéo cho bằng khung cao nhất.
 */
const EVEN_FIELDS =
  '[&_input]:h-9 [&_input]:pl-3 [&_input]:text-left [&:not(:has(input,textarea,[role=combobox]))_[data-slot=value-box]]:flex-1'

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
      <div className={cn('grid gap-x-4 gap-y-3 sm:grid-cols-2', EVEN_FIELDS, className)}>{children}</div>
    </section>
  )
}

/** Khung của giá trị chỉ xem: nền xám, viền nhạt, cao bằng ô nhập để các cột thẳng hàng; chữ vẫn bôi đen, chép được. */
export const READ_ONLY_BOX = 'min-h-9 rounded-md border bg-row-stripe px-3 py-[7px] text-sm font-medium break-words'

/**
 * Ô chỉ đọc: tên in đậm, giá trị nằm trong khung xám (chủ dự án 31/12, thay cho chữ thường của plan điều 60). Khung xám đã nói là
 * chỉ xem nên không ghi thêm chữ. Trống thì ghi *Chưa ghi*; số máy tính ra thì truyền `emptyText` *Chưa có*.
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
    <div className={cn('flex min-w-0 flex-col gap-1.5', full && 'col-span-full')}>
      <p data-slot="label" className="text-sm leading-none font-semibold">
        {label}
      </p>
      <div data-slot="value-box" className={cn(READ_ONLY_BOX, multiline && 'whitespace-pre-wrap')}>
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
  if (!state?.failed) return <span className="text-xs leading-none font-normal text-muted-foreground">Tự lưu</span>
  return (
    <span className="text-xs leading-none font-semibold text-destructive">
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
