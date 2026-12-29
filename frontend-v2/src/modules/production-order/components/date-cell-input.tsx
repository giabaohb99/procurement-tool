import { useEffect, useRef, useState, type FocusEvent } from 'react'
import { CalendarIcon } from 'lucide-react'

import { Calendar } from '@/shared/ui/calendar'
import { Input } from '@/shared/ui/input'
import { Popover, PopoverAnchor, PopoverContent } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { parseLocalDate, toDateInputValue } from '@/shared/utils/format-date'

import { formatIsoDate, parseTypedDate, todayIso } from '../utils/parse-typed-date'

interface DateCellInputProps {
  /** `yyyy-mm-dd`, rỗng là chưa có ngày. */
  value: string
  /** Chỉ gọi khi ngày HỢP LỆ và khác giá trị cũ (rời ô, Enter, hoặc chọn trên lịch). */
  onChange: (value: string) => void
  /** Rời ô mà ngày đúng bằng `value` (ví dụ gõ lại ngày cũ sau một lượt lưu hỏng). */
  onUnchanged?: () => void
  /** Báo ô đang sai (gõ ngày không có thật) để form chặn Lưu. */
  onInvalidChange?: (invalid: boolean) => void
  disabled?: boolean
  size?: 'sm' | 'default'
  /**
   * Lưới nhập liệu dày: đi bằng Tab thì KHÔNG tự sổ lịch để gõ liền tay như Excel; bấm chuột vào ô vẫn sổ.
   */
  denseGrid?: boolean
  className?: string
  id?: string
  'aria-label'?: string
  /** Mốc tính năm khi gõ thiếu năm; mặc định hôm nay. */
  today?: string
}

/**
 * Ô ngày GÕ ĐƯỢC (A1 chốt câu 2 ngày 26/12/2026): gõ `5/1`, rời ô thành `05/01/2027`. Gõ sai thì viền đỏ, giữ nguyên
 * chữ để sửa, không lưu.
 *
 * Bấm vào ô (hoặc Tab tới) là sổ lịch, như ô ngày của Đơn mua hàng (chủ dự án bấm thử ngày 29/12: bấm vào ô không thấy
 * lịch). Lịch không cướp con trỏ nên vẫn gõ được khi đang mở, và chạy theo ngày đang gõ. Chọn ngày thì lưu và đóng; Esc,
 * Enter, rời ô thì đóng.
 */
export function DateCellInput({
  value,
  onChange,
  onUnchanged,
  onInvalidChange,
  disabled,
  size = 'default',
  denseGrid = false,
  className,
  id,
  'aria-label': ariaLabel,
  today,
}: DateCellInputProps) {
  const [text, setText] = useState(() => formatIsoDate(value))
  const [invalid, setInvalid] = useState(false)
  const [open, setOpen] = useState(false)
  const focused = useRef(false)
  const boxRef = useRef<HTMLDivElement>(null)
  const calendarRef = useRef<HTMLDivElement>(null)

  //  Giá trị đổi từ ngoài (nạp lại dữ liệu, hoàn tác) thì vẽ lại chữ, trừ lúc người dùng đang gõ.
  useEffect(() => {
    if (focused.current) return
    setText(formatIsoDate(value))
    setInvalid(false)
  }, [value])

  function markInvalid(next: boolean) {
    setInvalid(next)
    onInvalidChange?.(next)
  }

  function commit() {
    const result = parseTypedDate(text, today ?? todayIso())
    if (!result.ok) {
      markInvalid(true)
      return
    }
    if (invalid) markInvalid(false)
    setText(formatIsoDate(result.value))
    if (result.value !== value) onChange(result.value)
    else onUnchanged?.()
  }

  function pick(date: Date | undefined) {
    setOpen(false)
    focused.current = false
    //  Bấm lại đúng ngày đang chọn thì lịch trả rỗng: chỉ đóng, không xóa ngày.
    if (!date) return commit()
    const iso = toDateInputValue(date)
    setText(formatIsoDate(iso))
    if (invalid) markInvalid(false)
    if (iso !== value) onChange(iso)
    else onUnchanged?.()
  }

  /** Đóng lịch khi con trỏ đã rời ô (bấm vào lịch rồi thôi): lúc rời ô chưa ghi nên ghi bù ở đây. */
  function changeOpen(next: boolean) {
    setOpen(next)
    if (!next && !focused.current) commit()
  }

  function handleBlur(event: FocusEvent) {
    focused.current = false
    //  Bấm sang lịch: chưa ghi chữ đang gõ dở, chờ người dùng chọn ngày.
    if (calendarRef.current?.contains(event.relatedTarget as Node | null)) return
    setOpen(false)
    commit()
  }

  const keepOpenInsideBox = (event: Event) => {
    if (boxRef.current?.contains(event.target as Node | null)) event.preventDefault()
  }

  const typed = parseTypedDate(text, today ?? todayIso())
  const shown = parseLocalDate(typed.ok ? typed.value : value)

  return (
    <Popover open={open && !disabled} onOpenChange={changeOpen}>
      <PopoverAnchor asChild>
        <div ref={boxRef} className={cn('relative min-w-0', className)}>
          <Input
            id={id}
            aria-label={ariaLabel}
            aria-invalid={invalid || undefined}
            aria-haspopup="dialog"
            aria-expanded={open}
            title={invalid ? 'Ngày không hợp lệ, gõ dạng dd/mm/yyyy hoặc dd/mm' : undefined}
            inputMode="numeric"
            autoComplete="off"
            placeholder="dd/mm/yyyy"
            value={text}
            disabled={disabled}
            className={cn(
              'min-w-0 pr-8 tabular-nums',
              size === 'sm' && 'h-8 pl-2 text-sm',
              invalid && 'border-destructive focus-visible:ring-destructive/40',
            )}
            onFocus={() => {
              focused.current = true
              if (!denseGrid) setOpen(true)
            }}
            onClick={() => setOpen(true)}
            onChange={(event) => setText(event.target.value)}
            onBlur={handleBlur}
            onKeyDown={(event) => {
              if (event.key === 'Enter') {
                //  Không để Enter gửi form cha (bẫy biểu mẫu ở skill them-man-v2).
                event.preventDefault()
                setOpen(false)
                commit()
              }
            }}
          />
          {/*  Biểu tượng nằm trong ô, bấm vào là bấm vào ô. */}
          <CalendarIcon aria-hidden className="pointer-events-none absolute top-1/2 right-2.5 size-4 -translate-y-1/2 opacity-60" />
        </div>
      </PopoverAnchor>
      <PopoverContent
        ref={calendarRef}
        className="w-auto p-0"
        align="start"
        aria-label="Chọn ngày"
        onOpenAutoFocus={(event) => event.preventDefault()}
        onCloseAutoFocus={(event) => event.preventDefault()}
        onPointerDownOutside={keepOpenInsideBox}
        onFocusOutside={keepOpenInsideBox}
      >
        <Calendar
          //  Gõ sang tháng khác thì lịch nhảy theo.
          key={shown ? `${shown.getFullYear()}-${shown.getMonth()}` : 'none'}
          mode="single"
          selected={shown}
          defaultMonth={shown}
          onSelect={pick}
        />
      </PopoverContent>
    </Popover>
  )
}
