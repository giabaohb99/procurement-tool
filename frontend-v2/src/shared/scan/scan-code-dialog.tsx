import { Camera, ScanLine } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { CameraCodeScanner } from './camera-code-scanner'

const MAX_LENGTH = 200

interface ScanCodeDialogProps {
  title: string
  description: string
  submitLabel: string
  onScan: (value: string) => void
  onClose: () => void
  /** Kết quả hoặc câu báo của nơi dùng, nằm dưới ô nhập. */
  children?: ReactNode
}

/**
 * Hộp quét mã dùng chung (duoc-CR-889). Điện thoại bật camera ngay; máy tính đứng sẵn ở ô nhập cho máy quét cầm tay (máy quét gõ chữ rồi
 * tự nhấn Enter), camera là nút bấm thêm.
 */
export function ScanCodeDialog({ title, description, submitLabel, onScan, onClose, children }: ScanCodeDialogProps) {
  const isMobile = useIsMobile()
  const [isCameraOn, setCameraOn] = useState(isMobile)
  const [typed, setTyped] = useState('')
  const submit = () => {
    const value = typed.trim()
    if (!value) return
    onScan(value)
    //  Xóa ô để quét cái tiếp theo, không dính vào chuỗi cũ.
    setTyped('')
  }

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md" onOpenAutoFocus={(event) => isMobile && event.preventDefault()}>
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        {isCameraOn && <CameraCodeScanner onDetect={onScan} />}
        <div className="flex gap-2">
          <div className="relative min-w-0 flex-1">
            <ScanLine aria-hidden className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground" />
            <Input aria-label="Mã vừa quét hoặc gõ tay" className="pl-8" autoComplete="off" maxLength={MAX_LENGTH} value={typed}
              placeholder={isMobile ? 'Hoặc gõ mã' : 'Quét bằng máy quét, hoặc gõ mã'} onChange={(event) => setTyped(event.target.value)}
              onKeyDown={(event) => {
                if (event.key !== 'Enter') return
                //  Hộp có thể nằm trong một biểu mẫu: Enter của máy quét không được lưu biểu mẫu đó.
                event.preventDefault()
                submit()
              }} />
          </div>
          <Button type="button" disabled={!typed.trim()} onClick={submit}>{submitLabel}</Button>
        </div>
        {!isCameraOn && <Button type="button" variant="outline" onClick={() => setCameraOn(true)}><Camera />Quét bằng camera</Button>}
        {children}
      </DialogContent>
    </Dialog>
  )
}
