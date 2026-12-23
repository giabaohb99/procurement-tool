import { useState } from 'react'

import { Input } from '@/shared/ui/input'

/** Trần của máy chủ cho quy cách thùng, hộp (`MAX_PACK`). */
const MAX_PACK_QTY = 1_000_000

interface PackQtyInputProps {
  id?: string
  /** Tên ô cho trình đọc màn hình, ví dụ *Quy cách thùng*. */
  label: string
  /** 0 = chưa khai. */
  value: number
  onChange: (value: number) => void
  /** Đơn vị thành phẩm (Chai, Gói…); chưa biết thì ghi *đơn vị*. */
  unitName?: string
  pack: 'thùng' | 'hộp'
  placeholder?: string
  disabled?: boolean
}

/**
 * Ô nhập quy cách thùng / hộp (duoc-CR-872): số nguyên không âm, đuôi ghi rõ *Chai / thùng* ngay trong ô, vì chỉ có con số thì người
 * nhập không biết đang hỏi số gì. Lọc ký tự lạ lúc gõ; cho xóa trống tạm (trống = 0 = chưa khai).
 */
export function PackQtyInput({ id, label, value, onChange, unitName, pack, placeholder, disabled }: PackQtyInputProps) {
  const [text, setText] = useState(value > 0 ? String(value) : '')
  if (Number(text || 0) !== value) setText(value > 0 ? String(value) : '')
  return (
    <div className="relative">
      <Input
        id={id} aria-label={label} inputMode="numeric" maxLength={7} value={text} placeholder={placeholder} disabled={disabled} className="pr-24"
        onChange={(e) => {
          const digits = e.target.value.replace(/\D/g, '')
          const next = Math.min(Number(digits || 0), MAX_PACK_QTY)
          setText(Number(digits || 0) === next ? digits : String(next))
          onChange(next)
        }}
        onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()}
      />
      <span className="pointer-events-none absolute inset-y-0 right-3 flex max-w-20 items-center text-[13px] text-muted-foreground">
        <span className="truncate">{unitName || 'đơn vị'}</span><span className="shrink-0 whitespace-pre"> / {pack}</span>
      </span>
    </div>
  )
}
