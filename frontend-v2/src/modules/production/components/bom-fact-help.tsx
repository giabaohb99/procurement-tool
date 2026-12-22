import { Info } from 'lucide-react'

import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'

export interface BomFactHint {
  label: string
  text: string
}

/**
 * Điện thoại (duoc-CR-838): thay các nút (i) lặp ở từng mục bằng MỘT nút *Giải thích các mục* cuối khối, bấm ra một hộp kể đủ lời giải thích.
 * Màn rộng không dùng (mỗi mục vẫn có nút (i) riêng ở `BomFactItem`).
 */
export function BomFactHelp({ hints }: { hints: BomFactHint[] }) {
  if (hints.length === 0) return null
  return (
    <div className="shrink-0 md:hidden">
      <Popover>
        <PopoverTrigger asChild>
          <button
            type="button"
            aria-label="Giải thích các mục"
            className="-my-1.5 inline-flex h-7 cursor-pointer items-center gap-1 rounded-md text-xs font-medium text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring/50"
          >
            <Info className="size-3.5" aria-hidden />
            Giải thích
          </button>
        </PopoverTrigger>
        <PopoverContent align="end" className="w-[min(20rem,calc(100vw-2rem))] space-y-2 p-3 text-xs leading-relaxed">
          {hints.map((h) => (
            <p key={h.label}>
              <span className="font-semibold">{h.label}: </span>
              {h.text}
            </p>
          ))}
        </PopoverContent>
      </Popover>
    </div>
  )
}
