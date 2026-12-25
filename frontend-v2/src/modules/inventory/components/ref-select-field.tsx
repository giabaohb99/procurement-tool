import type { ReactNode } from 'react'

import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'

interface RefSelectFieldProps {
  id: string
  label: string
  hint?: ReactNode
  /** id đang chọn; `null` là chưa chọn. */
  value: number | null
  onChange: (value: number | null) => void
  options: SearchSelectOption[]
  /** Nhãn của giá trị đang lưu khi nó không nằm trong `options` (danh sách tìm tại máy chủ chỉ trả 30 dòng). */
  currentLabel?: string
  placeholder?: string
  readOnly?: boolean
  onSearchChange?: (keyword: string) => void
  /** Câu lỗi của máy chủ cho riêng ô này, hiện ngay dưới ô (không chỉ ở thông báo góc màn). */
  error?: string | null
}

/**
 * Ô chọn MỘT bản ghi tham chiếu (kho tổng, công ty, nơi gia công) cho biểu mẫu: có ô tìm, có nút bỏ chọn — ô chọn của khung
 * CRUD không bỏ chọn được, mà các ô này để trống là một giá trị có nghĩa (kho không thuộc kho tổng nào).
 * Lưu `null` khi bỏ chọn, không lưu `0`: cột ở máy chủ là khóa ngoài cho phép rỗng.
 */
export function RefSelectField({
  id,
  label,
  hint,
  value,
  onChange,
  options,
  currentLabel,
  placeholder = 'Chọn…',
  readOnly,
  onSearchChange,
  error,
}: RefSelectFieldProps) {
  const selected = value ? String(value) : ''
  const shown =
    selected && currentLabel && !options.some((option) => option.value === selected)
      ? [...options, { value: selected, label: currentLabel }]
      : options

  return (
    <div className="max-w-xl space-y-1.5">
      <Label htmlFor={id}>{label}</Label>
      {readOnly ? (
        <ReadOnlyValue>{shown.find((option) => option.value === selected)?.label ?? ''}</ReadOnlyValue>
      ) : (
        <SearchSelect
          id={id}
          value={selected}
          onChange={(next) => onChange(next ? Number(next) : null)}
          options={shown}
          placeholder={placeholder}
          clearable
          onSearchChange={onSearchChange}
        />
      )}
      {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
      {error && (
        <p role="alert" className="text-xs text-destructive">
          {error}
        </p>
      )}
    </div>
  )
}
