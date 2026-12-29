import { cn } from '@/shared/utils/cn'

/** Câu báo dưới tên khoản khi khoản chưa tính được. */
export function WasteLineNote({ text, className }: { text: string; className?: string }) {
  return <span className={cn('block text-xs text-destructive', className)}>{text}</span>
}
