import { useState, type KeyboardEvent } from 'react'

import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { cn } from '@/shared/utils/cn'

export const MAX_WASTE_NAME = 60

/** Ô nhập và ô chọn trong bảng cao 28px cho dòng thấp; khổ điện thoại giữ 32px để dễ chạm. */
export const TABLE_FIELD_SIZE = 'h-8 md:h-7 md:px-2 md:data-[size=sm]:h-7'

/**
 * Ô nhập nằm trong bảng: để yên thì nhìn như chữ của bảng, rê chuột hay đang gõ mới hiện viền. Khổ điện thoại không rê chuột được nên
 * giữ viền để biết là sửa được.
 */
export const TABLE_FIELD_CLASS =
  'md:border-transparent md:bg-transparent md:shadow-none md:hover:border-input md:focus-visible:border-ring md:data-[state=open]:border-ring md:dark:bg-transparent'

/** Ghi thay đổi, trả `false` khi hỏng (nơi gọi đã báo lỗi) để ô về số cũ. */
type SaveChange<T> = (value: T) => Promise<boolean>

interface InlineFieldProps<T> {
  label: string
  saved: T
  onSave: SaveChange<T>
  className?: string
}

/** Enter trong ô nhập coi như rời ô; bộ gõ tiếng Việt dùng Enter để chốt chữ đang ghép thì bỏ qua. */
function blurOnEnter(event: KeyboardEvent<HTMLElement>) {
  if (event.key === 'Enter' && !event.nativeEvent.isComposing && event.target instanceof HTMLInputElement) event.target.blur()
}

/** Tên khoản sửa tại chỗ: rời ô là lưu, để trống thì về tên cũ. */
export function WasteNameField({ label, saved, onSave, className }: InlineFieldProps<string>) {
  const [name, setName] = useState(saved)
  if (useHasChanged(saved)) setName(saved)
  const commit = async () => {
    const next = name.trim()
    if (!next || next === saved || !(await onSave(next))) setName(saved)
  }
  return (
    <Input
      aria-label={label}
      className={cn(TABLE_FIELD_SIZE, TABLE_FIELD_CLASS, className)}
      maxLength={MAX_WASTE_NAME}
      value={name}
      onChange={(e) => setName(e.target.value)}
      onBlur={() => void commit()}
      onKeyDown={blurOnEnter}
    />
  )
}

/** Đơn vị ghi mờ cạnh số. */
export function WasteQtySuffix({ text }: { text: string }) {
  return text ? <span className="shrink-0 text-xs text-muted-foreground">{text}</span> : null
}

/** Số lượng sửa tại chỗ: rời ô là lưu. `suffix` là đơn vị ghi mờ cạnh số. */
export function WasteQtyField({ label, saved, onSave, suffix, max }: InlineFieldProps<number> & { suffix: string; max: number }) {
  const [qty, setQty] = useState(saved)
  if (useHasChanged(saved)) setQty(saved)
  const commit = async () => {
    if (qty !== saved && !(await onSave(qty))) setQty(saved)
  }
  return (
    <span className="flex items-center gap-1" onBlur={() => void commit()} onKeyDown={blurOnEnter}>
      <NumberInput groupWhileTyping aria-label={label} className={cn(TABLE_FIELD_SIZE, TABLE_FIELD_CLASS, 'w-full text-right')} placeholder="0" maxDecimals={3} max={max} value={qty} onChange={setQty} />
      <WasteQtySuffix text={suffix} />
    </span>
  )
}
