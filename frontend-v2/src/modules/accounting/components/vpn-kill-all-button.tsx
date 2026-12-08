import { Unplug } from 'lucide-react'
import { useRef } from 'react'
import { toast } from 'sonner'

import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { useKillVpnSession, useVpnActionGate } from '../hooks/use-vpn-admin'

interface VpnKillAllButtonProps {
  /** Id phiên BẢN GƯƠNG của mọi máy chủ người này đang nối. */
  sessionIds: number[]
  /** Tên người — đọc trong câu xác nhận để khỏi ngắt nhầm. */
  personName: string
}

/**
 * Thao tác nhanh "Ngắt tất cả" ở khối Giám sát truy cập (anh Được 08/12/2026): ngắt mọi máy chủ một người đang nối trong
 * một lần bấm. Gửi lần lượt từng lệnh ngắt (webvpn không có lệnh ngắt theo người); lệnh nào lỗi thì `httpClient` đã toast,
 * cuối cùng báo số máy đã ngắt. Không có `vpn_session.write` thì không vẽ. Chặn bấm chồng bằng `useRef`.
 */
export function VpnKillAllButton({ sessionIds, personName }: VpnKillAllButtonProps) {
  const gate = useVpnActionGate('vpn_session', 'write')
  const kill = useKillVpnSession()
  const busy = useRef(false)
  if (!gate.visible || sessionIds.length === 0) return null

  const run = async () => {
    if (busy.current) return
    busy.current = true
    let done = 0
    try {
      for (const id of sessionIds) {
        try {
          await kill.mutateAsync(id)
          done += 1
        } catch {
          //  Câu lỗi của máy chủ đã toast; ngắt tiếp các máy còn lại.
        }
      }
      if (done > 0) toast.success(`Đã ngắt ${done}/${sessionIds.length} máy chủ của ${personName}`)
    } finally {
      busy.current = false
    }
  }

  return (
    <span title={gate.hint} className="shrink-0">
      <ConfirmIconButton
        icon={Unplug}
        label="Ngắt tất cả"
        title={`Ngắt mọi máy chủ của ${personName}`}
        destructive
        className="h-7 px-2 text-xs"
        disabled={gate.disabled || kill.isPending}
        confirmTitle={`Ngắt ${sessionIds.length} máy chủ của ${personName}?`}
        confirmDescription="Mọi phiên đang mở của người này bị ngắt ngay. Người đó vẫn còn quyền, mở app nối lại được — muốn chặn hẳn thì Chặn IP hoặc thu quyền."
        confirmLabel="Ngắt tất cả"
        onConfirm={() => void run()}
      />
    </span>
  )
}
