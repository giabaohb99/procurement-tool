import { ChevronDown, TriangleAlert } from 'lucide-react'
import { useState } from 'react'

import { cn } from '@/shared/utils/cn'

export interface BomWarningItem {
  key: string
  text: string
}

/** Quá số này thì chỉ hiện vài dòng đầu, phần còn lại mở bằng nút. */
const SHOW_ALL_UP_TO = 3
const PREVIEW_COUNT = 2

/**
 * Dải cảnh báo của bản hoặc của kết quả bung. Chỉ để đọc, không bao giờ chặn nút nào. Ít thì hiện đủ; nhiều (trên 3)
 * thì thu gọn còn hai dòng đầu và nút *Xem thêm N cảnh báo* để dải không đẩy bảng dòng xuống.
 */
export function BomWarningList({ title, items }: { title: string; items: BomWarningItem[] }) {
  const [open, setOpen] = useState(false)
  if (items.length === 0) return null
  const collapsible = items.length > SHOW_ALL_UP_TO
  const shown = collapsible && !open ? items.slice(0, PREVIEW_COUNT) : items
  return (
    <div role="alert" className="rounded-md border border-warning/40 border-l-4 border-l-warning bg-warning/10 px-3 py-2 text-sm">
      <p className="flex items-center gap-2 font-medium text-foreground">
        <TriangleAlert className="size-4 shrink-0 text-warning" aria-hidden />
        {title} ({items.length})
      </p>
      <ul className="mt-1 space-y-0.5 pl-6 text-foreground">
        {shown.map((item) => (
          <li key={item.key} className="list-disc break-words">
            {item.text}
          </li>
        ))}
      </ul>
      {collapsible && (
        <button
          type="button"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
          className="mt-1 ml-6 inline-flex cursor-pointer items-center gap-1 text-xs font-medium text-warning hover:underline"
        >
          <ChevronDown className={cn('size-3.5 transition-transform', open && 'rotate-180')} aria-hidden />
          {open ? 'Thu gọn' : `Xem thêm ${items.length - PREVIEW_COUNT} cảnh báo`}
        </button>
      )}
    </div>
  )
}
