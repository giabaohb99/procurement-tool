import { useState } from 'react'

import { cn } from '@/shared/utils/cn'

/** Chữ dài quá hai dòng thì gấp lại, bấm Xem thêm để mở hết (ngưỡng ước theo số ký tự ở cột phải 360px). */
const CLAMP_CHARS = 90

export function ClampText({ prefix, text }: { prefix: string; text: string }) {
  const [open, setOpen] = useState(false)
  const long = text.length > CLAMP_CHARS || text.includes('\n')
  return (
    <div>
      <p className={cn('whitespace-pre-line break-words', long && !open && 'line-clamp-2')}>
        {prefix}
        {text}
      </p>
      {long && (
        <button
          type="button"
          className="text-xs font-medium text-primary hover:underline"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
        >
          {open ? 'Thu gọn' : 'Xem thêm'}
        </button>
      )}
    </div>
  )
}
