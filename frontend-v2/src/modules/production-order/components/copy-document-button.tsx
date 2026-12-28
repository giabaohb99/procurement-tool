import { useQueryClient } from '@tanstack/react-query'
import { Copy } from 'lucide-react'
import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import type { CopyResult } from '../types/common'
import { copyConfirmMessage, type CopyDocumentKind } from '../utils/copy-document'

interface CopyDocumentButtonProps {
  kind: CopyDocumentKind
  id: number
  code: string
  copy: (id: number) => Promise<CopyResult>
  toDetail: (id: number) => string
  /** Khóa truy vấn của danh sách chứng từ, làm mới để bản nháp mới hiện ngay. */
  invalidateKey: readonly unknown[]
}

/**
 * Nút *Nhân bản* ở trang chi tiết (plan điều 58): hỏi lại như hộp *Nhân bản phiếu* của Thu mua, máy chủ lập bản nháp
 * mới rồi mở luôn bản đó. Lỗi máy chủ (thiếu quyền, dòng không hợp lệ) do bộ chặn lỗi chung hiện câu.
 */
export function CopyDocumentButton({ kind, id, code, copy, toDetail, invalidateKey }: CopyDocumentButtonProps) {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  //  Chặn bấm đúp ngay trong tick; `busy` chỉ để khóa nút ở lượt vẽ sau.
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)

  async function run() {
    if (busyRef.current) return
    const ok = await confirm({
      title: kind === 'request' ? 'Nhân bản yêu cầu' : 'Nhân bản đơn',
      message: copyConfirmMessage(kind, code),
      confirmLabel: 'Nhân bản',
      cancelLabel: 'Hủy',
      tone: 'default',
    })
    if (!ok || busyRef.current) return
    busyRef.current = true
    setBusy(true)
    trackUiAction(UI_ACTION_CODE.COPY_DOCUMENT)
    try {
      const created = await copy(id)
      toast.success(created.message)
      void queryClient.invalidateQueries({ queryKey: invalidateKey })
      navigate(toDetail(created.id))
    } catch {
      //  Câu lỗi đã hiện qua bộ chặn lỗi chung.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  return (
    <Button variant="outline" disabled={busy} title="Nhân bản thành bản nháp mới" onClick={() => void run()}>
      <Copy className="size-4" />
      Nhân bản
    </Button>
  )
}
