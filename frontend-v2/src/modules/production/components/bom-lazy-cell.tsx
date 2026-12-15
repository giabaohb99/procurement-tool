import { useEffect, useRef, useState } from 'react'

import { cn } from '@/shared/utils/cn'

interface BomLazyCellProps {
  /** Dựng ô thật ngay (hộp dòng, thẻ): không lười. */
  eager?: boolean
  /** Chữ hiện khi ô chưa dựng. */
  text: string
  placeholder: string
  ariaLabel: string
  children: React.ReactNode
}

/**
 * Ô nặng (ô chọn Radix, ô tìm mã) của bảng 200 dòng chỉ dựng THẬT khi người dùng chạm tới (rà mã đợt 1b, N8): bình thường là một nút hiện chữ
 * giống ô chọn. Rê chuột là dựng sẵn (nên bấm tới nơi ô đã thật); bấm trúng nút khi chưa kịp dựng (cảm ứng) thì dựng rồi bấm hộ ô thật; Tab tới
 * thì dựng rồi đưa tiêu điểm sang ô thật. Giảm hơn 70% cây Radix lúc mở trang và bỏ 200 hook tìm mã nằm không.
 */
export function BomLazyCell({ eager, text, placeholder, ariaLabel, children }: BomLazyCellProps) {
  const [active, setActive] = useState(false)
  const after = useRef<'none' | 'focus' | 'click'>('none')
  const holder = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!active || after.current === 'none') return
    const control = holder.current?.querySelector<HTMLElement>('button, input')
    control?.focus()
    if (after.current === 'click') control?.click()
    after.current = 'none'
  }, [active])

  if (eager || active) return <div ref={holder}>{children}</div>
  const activate = (how: 'focus' | 'click') => {
    after.current = how
    setActive(true)
  }
  return (
    <button
      type="button"
      aria-label={ariaLabel}
      title={text}
      className={cn('flex h-8 w-full items-center rounded-md border border-input bg-background px-2 text-left text-sm shadow-xs', !text && 'text-muted-foreground')}
      onPointerEnter={() => setActive(true)}
      onFocus={() => activate('focus')}
      onClick={() => activate('click')}
    >
      <span className="truncate">{text || placeholder}</span>
    </button>
  )
}
