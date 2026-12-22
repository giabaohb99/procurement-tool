import { Info } from 'lucide-react'
import type { ReactNode } from 'react'

import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'

interface BomFactItemProps {
  /** Nhãn rõ nghĩa (vd "Làm tại"), cỡ chữ đủ tương phản, không dùng màu nhạt. */
  label: string
  /** Câu giải thích ngắn, hiện khi bấm biểu tượng (i); bỏ trống thì không có nút (i). */
  hint?: string
  /** Chiếm cả hàng của lưới (giá trị dài). */
  wide?: boolean
  children: ReactNode
}

/**
 * Một mục của lưới thông tin bản định mức (duoc-CR-836): nhãn rõ nghĩa trên (không biểu tượng trang trí, chỉ nút (i) mang nghĩa), giá trị đậm vừa dưới, nút (i) mở lời giải thích.
 * Điện thoại (duoc-CR-860): mỗi mục một dòng, nhãn trái giá trị phải, để số mục lẻ không chừa ô trống.
 * MỌI giá trị cùng một kiểu chữ (không mục nào xám nhạt hay đậm lệch) — "Làm trong nhà" cũng là giá trị bình thường.
 */
export function BomFactItem({ label, hint, wide, children }: BomFactItemProps) {
  return (
    <div className={cn('min-w-0 max-md:col-span-2 max-md:flex max-md:items-baseline max-md:justify-between max-md:gap-4', wide && 'col-span-2')}>
      <dt className="flex shrink-0 items-center gap-1 text-xs font-medium text-foreground/80 max-md:font-normal max-md:text-muted-foreground">
        <span>{label}</span>
        {hint && (
          <Popover>
            <PopoverTrigger asChild>
              <button
                type="button"
                aria-label={`Giải thích: ${label}`}
                className="-m-1 inline-flex shrink-0 rounded-full p-1 max-md:hidden text-foreground/60 hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring/50"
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
      <dd className="mt-0.5 min-w-0 break-words text-sm font-medium text-foreground max-md:mt-0 max-md:text-right max-md:text-[13px]">{children}</dd>
    </div>
  )
}
