import { TriangleAlert } from 'lucide-react'

import { cn } from '@/shared/utils/cn'

/** Một câu nhắc nhỏ về nhãn, đặt ngay tại dòng bị lệch. Chỉ nhắc, không chặn lưu. */
export function BomLabelNote({ text, className }: { text: string; className?: string }) {
  return (
    <p className={cn('flex items-start gap-1 text-xs text-foreground [overflow-wrap:anywhere]', className)}>
      <TriangleAlert className="mt-0.5 size-3 shrink-0 text-warning" aria-hidden />
      <span className="min-w-0 whitespace-normal">{text}</span>
    </p>
  )
}
