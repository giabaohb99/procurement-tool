import { Camera } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { CameraCodeScanner } from './camera-code-scanner'
import { ScanCodeInput } from './scan-code-input'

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

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md" onOpenAutoFocus={(event) => isMobile && event.preventDefault()}>
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        {isCameraOn && <CameraCodeScanner onDetect={onScan} />}
        <ScanCodeInput submitLabel={submitLabel} onScan={onScan} />
        {!isCameraOn && <Button type="button" variant="outline" onClick={() => setCameraOn(true)}><Camera />Quét bằng camera</Button>}
        {children}
      </DialogContent>
    </Dialog>
  )
}
