import { Loader2 } from 'lucide-react'

import { Button } from '@/shared/ui/button'

interface BomSaveBarProps {
  dirty: boolean
  saving: boolean
  /** Bản chưa có chữ ký dòng: không cho lưu mù (rà mã N4). */
  signatureMissing: boolean
  /** Số ô số đang chứa chữ sai: còn thì chặn Lưu (không gửi số cũ của ô sai) và cho nhảy tới ô đầu tiên. */
  invalidCount: number
  onJumpInvalid: () => void
  onSave: () => void
  onDiscard: () => void
  onExit: () => void
}

/** Thanh dưới dính đáy của chế độ sửa. Mọi nút `type="button"`; chống bấm đúp nằm ở `useBomSave` (`disabled` chỉ để báo hiệu). */
export function BomSaveBar({ dirty, saving, signatureMissing, invalidCount, onJumpInvalid, onSave, onDiscard, onExit }: BomSaveBarProps) {
  return (
    <div className="sticky bottom-0 z-30 -mx-1 flex flex-wrap items-center justify-between gap-2 border-t bg-card py-2 pl-3 pr-16 sm:pr-20 shadow-[0_-6px_12px_-8px_rgb(0_0_0/0.25)]">
      <span className="text-sm text-muted-foreground">
        {signatureMissing ? 'Bản chưa có chữ ký dòng, hãy tải lại trang rồi sửa tiếp' : dirty ? 'Có thay đổi chưa lưu' : 'Chưa có thay đổi'}
        {invalidCount > 0 && (
          <span className="ml-2 font-medium text-destructive">
            Còn {invalidCount} ô nhập sai.
            <Button type="button" variant="link" size="sm" className="h-auto px-1 py-0" onClick={onJumpInvalid}>Đến ô sai</Button>
          </span>
        )}
      </span>
      <div className="flex items-center gap-2 max-md:[&>button]:h-10">
        <Button type="button" variant="outline" size="sm" onClick={onExit} disabled={saving}>Thoát chế độ sửa</Button>
        <Button type="button" variant="outline" size="sm" onClick={onDiscard} disabled={saving || !dirty}>Hủy thay đổi</Button>
        <Button type="button" size="sm" className="max-md:min-w-20" onClick={onSave} disabled={saving || signatureMissing || invalidCount > 0}>
          {saving && <Loader2 className="size-4 animate-spin" />}
          Lưu
        </Button>
      </div>
    </div>
  )
}
