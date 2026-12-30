import { useEffect, useRef, useState } from 'react'
import { CalendarIcon } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { Calendar } from '@/shared/ui/calendar'
import { Input } from '@/shared/ui/input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { parseLocalDate, toDateInputValue } from '@/shared/utils/format-date'

import { formatIsoDate, parseTypedDate, todayIso } from '../utils/parse-typed-date'

interface DateCellInputProps {
  /** `yyyy-mm-dd`, rỗng là chưa có ngày. */
  value: string
  /** Chỉ gọi khi ngày HỢP LỆ và khác giá trị cũ (rời ô, Enter, hoặc chọn trên lịch). */
  onChange: (value: string) => void
  /** Báo ô đang sai (gõ ngày không có thật) để form chặn Lưu. */
  onInvalidChange?: (invalid: boolean) => void
  disabled?: boolean
  size?: 'sm' | 'default'
  /** Ẩn nút lịch, dùng ở lưới nhập liệu dày. */
  hideCalendar?: boolean
  className?: string
  id?: string
  'aria-label'?: string
  /** Mốc tính năm khi gõ thiếu năm; mặc định hôm nay. */
  today?: string
}

/**
 * Ô ngày GÕ ĐƯỢC (A1 chốt câu 2 ngày 26/12/2026): gõ `5/1`, rời ô thành `05/01/2027`.
 * Kèm nút lịch để chọn bằng chuột. Gõ sai thì viền đỏ, giữ nguyên chữ để sửa, không lưu.
 *
 * Đặt tạm trong thư mục tính năng; sau đưa thành một lựa chọn của `DatePicker` chung.
 */
export function DateCellInput({
  value,
  onChange,
  onInvalidChange,
  disabled,
  size = 'default',
  hideCalendar,
  className,
  id,
  'aria-label': ariaLabel,
  today,
}: DateCellInputProps) {
  const [text, setText] = useState(() => formatIsoDate(value))
  const [invalid, setInvalid] = useState(false)
  const [open, setOpen] = useState(false)
  const focused = useRef(false)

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
  }

  function pick(date: Date | undefined) {
    setOpen(false)
    if (!date) return
    const iso = toDateInputValue(date)
    setText(formatIsoDate(iso))
    if (invalid) markInvalid(false)
    if (iso !== value) onChange(iso)
  }

  return (
    <div className={cn('flex items-center gap-1', className)}>
      <Input
        id={id}
        aria-label={ariaLabel}
        aria-invalid={invalid || undefined}
        title={invalid ? 'Ngày không hợp lệ, gõ dạng dd/mm/yyyy hoặc dd/mm' : undefined}
        inputMode="numeric"
        placeholder="dd/mm/yyyy"
        value={text}
        disabled={disabled}
        className={cn(
          'min-w-0 tabular-nums',
          size === 'sm' && 'h-8 px-2 text-sm',
          invalid && 'border-destructive focus-visible:ring-destructive/40',
        )}
        onFocus={() => {
          focused.current = true
        }}
        onChange={(event) => setText(event.target.value)}
        onBlur={() => {
          focused.current = false
          commit()
        }}
        onKeyDown={(event) => {
          if (event.key === 'Enter') {
            //  Không để Enter gửi form cha (bẫy biểu mẫu ở skill them-man-v2).
            event.preventDefault()
            commit()
          }
        }}
      />
      {!hideCalendar && (
        <Popover open={open} onOpenChange={setOpen}>
          <PopoverTrigger asChild>
            <Button
              type="button"
              variant="ghost"
              size="icon"
              tabIndex={-1}
              disabled={disabled}
              aria-label="Chọn ngày trên lịch"
              className={cn('shrink-0', size === 'sm' ? 'size-8' : 'size-9')}
            >
              <CalendarIcon className="size-4 opacity-60" />
            </Button>
          </PopoverTrigger>
          <PopoverContent className="w-auto p-0" align="end">
            <Calendar
              mode="single"
              autoFocus
              selected={parseLocalDate(value)}
              defaultMonth={parseLocalDate(value)}
              onSelect={pick}
            />
          </PopoverContent>
        </Popover>
      )}
    </div>
  )
}
