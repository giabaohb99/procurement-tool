import { Unplug } from 'lucide-react'
import { useRef } from 'react'
import { toast } from 'sonner'

import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { useKillVpnSession, useVpnActionGate } from '../hooks/use-vpn-admin'
import { type VpnActivityItem, isVpnKillableItem } from '../utils/vpn-activity'
import { getVpnSessionLabel } from '../utils/vpn-session-label'

interface VpnKillSessionButtonProps {
  /** Id phiên BẢN GƯƠNG. */
  sessionId: number
  /** "Nguyễn An — MISA": đọc trong câu xác nhận để khỏi ngắt nhầm người. */
  label: string
}

/**
 * Nút "Ngắt" một phiên kết nối đang mở (`POST /api/vpn/sessions/{id}/kill`, duoc-CR-805). Không có `vpn_session.write`
 * thì không vẽ; đang đồng bộ một chiều thì khóa kèm lời giải thích. Chặn bấm đúp bằng `useRef`.
 */
export function VpnKillSessionButton({ sessionId, label }: VpnKillSessionButtonProps) {
  const gate = useVpnActionGate('vpn_session', 'write')
  const kill = useKillVpnSession()
  const busy = useRef(false)
  if (!gate.visible) return null

  const run = () => {
    if (busy.current) return
    busy.current = true
    kill.mutate(sessionId, {
      onSuccess: () => toast.success(`Đã ngắt phiên ${label}`),
      onSettled: () => {
        busy.current = false
      },
    })
  }

  return (
    <span title={gate.hint} className="shrink-0" onClick={(e) => e.stopPropagation()}>
      <ConfirmIconButton
        icon={Unplug}
        label="Ngắt"
        title={`Ngắt phiên ${label}`}
        destructive
        className="h-7 px-2 text-xs"
        disabled={gate.disabled || kill.isPending}
        confirmTitle="Ngắt phiên kết nối?"
        confirmDescription={`Phiên ${label} sẽ bị ngắt ngay. Người dùng phải kết nối lại nếu còn quyền.`}
        confirmLabel="Ngắt"
        onConfirm={run}
      />
    </span>
  )
}

/** Ô thao tác cuối dòng Hoạt động: chỉ dòng kết nối ĐANG mở và biết id phiên mới có nút Ngắt. */
export function VpnKillActivityAction({ item }: { item: VpnActivityItem }) {
  if (!isVpnKillableItem(item)) return null
  return <VpnKillSessionButton sessionId={item.sessionId} label={getVpnSessionLabel(item.person, item.target)} />
}
