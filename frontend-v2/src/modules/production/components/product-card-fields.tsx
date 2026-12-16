import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'

/** Giá trị coi là trống: ô không vẽ gì (không ghi câu *chưa có*). */
const isBlank = (value: ReactNode): boolean => value === null || value === undefined || value === false || value === ''

/** Lưới nhãn / giá trị của thẻ trên màn hẹp (duoc-CR-834): hai cột, ô `wide` chiếm cả hàng. */
export function CardFields({ children, className }: { children: ReactNode; className?: string }) {
  return <dl className={cn('grid grid-cols-2 gap-x-3 gap-y-2', className)}>{children}</dl>
}

interface CardFieldProps {
  label: string
  children: ReactNode
  /** Thông tin dài (tên, ghi chú): chiếm cả hàng. */
  wide?: boolean
  /** Số / tiền: canh phải ở cột phải để các thẻ liền nhau đọc thẳng hàng. */
  numeric?: boolean
  className?: string
}

/** Một ô của thẻ: nhãn nhỏ nhạt bên trên, giá trị vừa đậm bên dưới; giá trị trống thì bỏ cả ô. */
export function CardField({ label, children, wide, numeric, className }: CardFieldProps) {
  if (isBlank(children)) return null
  return (
    <div className={cn('min-w-0', wide && 'col-span-2', className)}>
      <dt className="text-[11px] leading-4 text-muted-foreground">{label}</dt>
      <dd className={cn('break-words text-sm font-medium [overflow-wrap:anywhere]', numeric && 'tabular-nums')}>{children}</dd>
    </div>
  )
}
