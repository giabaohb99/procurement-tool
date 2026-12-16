import { Info, type LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'

interface BomFactItemProps {
  /** Nhãn rõ nghĩa (vd "Làm tại"), cỡ chữ đủ tương phản, không dùng màu nhạt. */
  label: string
  icon: LucideIcon
  /** Câu giải thích ngắn, hiện khi bấm biểu tượng (i); bỏ trống thì không có nút (i). */
  hint?: string
  /** Chiếm cả hàng của lưới (giá trị dài). */
  wide?: boolean
  children: ReactNode
}

/**
 * Một mục của lưới thông tin bản định mức (duoc-CR-836): biểu tượng + nhãn rõ nghĩa trên, giá trị đậm vừa dưới, nút (i) mở lời giải thích.
 * MỌI giá trị cùng một kiểu chữ (không mục nào xám nhạt hay đậm lệch) — "Làm trong nhà" cũng là giá trị bình thường.
 */
export function BomFactItem({ label, icon: Icon, hint, wide, children }: BomFactItemProps) {
  return (
    <div className={cn('min-w-0', wide && 'col-span-2')}>
      <dt className="flex items-center gap-1 text-xs font-medium text-foreground/80">
        <Icon className="size-3.5 shrink-0 text-foreground/60" aria-hidden />
        <span>{label}</span>
        {hint && (
          <Popover>
            <PopoverTrigger asChild>
              <button
                type="button"
                aria-label={`Giải thích: ${label}`}
                className="-m-1 inline-flex shrink-0 rounded-full p-1 text-foreground/60 hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring/50"
              >
                <Info className="size-3.5" aria-hidden />
              </button>
            </PopoverTrigger>
            <PopoverContent align="start" className="w-64 p-3 text-xs leading-relaxed">
              {hint}
            </PopoverContent>
          </Popover>
        )}
      </dt>
      <dd className="mt-0.5 break-words text-sm font-medium text-foreground">{children}</dd>
    </div>
  )
}
