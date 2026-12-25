import { ScanLine } from 'lucide-react'
import { useState } from 'react'

import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'

const MAX_LENGTH = 200

interface ScanCodeInputProps {
  submitLabel: string
  onScan: (value: string) => void
  /** Trang quét trên máy tính: đứng sẵn ở ô để máy quét cầm tay bắn vào. Trong hộp thoại thì hộp tự đặt con trỏ. */
  autoFocus?: boolean
}

/** Ô nhận mã từ máy quét cầm tay (gõ chữ rồi tự nhấn Enter) hoặc gõ tay. */
export function ScanCodeInput({ submitLabel, onScan, autoFocus }: ScanCodeInputProps) {
  const isMobile = useIsMobile()
  const [typed, setTyped] = useState('')
  const submit = () => {
    const value = typed.trim()
    if (!value) return
    onScan(value)
    //  Xóa ô để quét cái tiếp theo, không dính vào chuỗi cũ.
    setTyped('')
  }

  return (
    <div className="flex gap-2">
      <div className="relative min-w-0 flex-1">
        <ScanLine aria-hidden className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input aria-label="Mã vừa quét hoặc gõ tay" className="pl-8" autoComplete="off" autoFocus={autoFocus} maxLength={MAX_LENGTH} value={typed}
          placeholder={isMobile ? 'Hoặc gõ mã' : 'Quét bằng máy quét, hoặc gõ mã'} onChange={(event) => setTyped(event.target.value)}
          onKeyDown={(event) => {
            if (event.key !== 'Enter') return
            //  Ô có thể nằm trong một biểu mẫu: Enter của máy quét không được lưu biểu mẫu đó.
            event.preventDefault()
            submit()
          }} />
      </div>
      <Button type="button" disabled={!typed.trim()} onClick={submit}>{submitLabel}</Button>
    </div>
  )
}
