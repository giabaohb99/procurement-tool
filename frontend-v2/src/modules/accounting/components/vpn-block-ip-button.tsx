import { Ban } from 'lucide-react'
import { useRef } from 'react'
import { toast } from 'sonner'

import { Badge } from '@/shared/ui/badge'
import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { useBlockVpnIp, useVpnActionGate } from '../hooks/use-vpn-admin'

interface VpnBlockIpButtonProps {
  ip: string
  /** IP này đã nằm trong danh sách chặn — hiện nhãn "Đã chặn" thay cho nút. */
  blocked: boolean
}

/**
 * Nút "Chặn" IP trên từng dòng của khối Giám sát truy cập (duoc-CR-805, anh Được 07/12/2026: "chặn ip trên từng row").
 * webvpn có sẵn lệnh `POST /blocked-ips` nhưng chưa có màn (AUTH-15), nên đây là chỗ bấm. Lý do để trống — muốn ghi lý
 * do / bỏ chặn thì dùng hộp "IP bị chặn" ở đầu khối. Không có `vpn_session.write` thì không vẽ nút.
 */
export function VpnBlockIpButton({ ip, blocked }: VpnBlockIpButtonProps) {
  const gate = useVpnActionGate('vpn_session', 'write')
  const block = useBlockVpnIp()
  const busy = useRef(false)
  if (blocked) {
    return (
      <Badge variant="destructive" className="shrink-0">
        Đã chặn
      </Badge>
    )
  }
  if (!gate.visible) return null

  const run = () => {
    if (busy.current) return
    busy.current = true
    block.mutate(
      { ip, reason: '' },
      {
        onSuccess: () => toast.success(`Đã chặn IP ${ip}`),
        onSettled: () => {
          busy.current = false
        },
      },
    )
  }

  return (
    <span title={gate.hint} className="shrink-0">
      <ConfirmIconButton
        icon={Ban}
        label="Chặn"
        title={`Chặn IP ${ip}`}
        destructive
        className="h-7 px-2 text-xs"
        disabled={gate.disabled || block.isPending}
        confirmTitle={`Chặn IP ${ip}?`}
        confirmDescription="Webvpn sẽ từ chối mọi lần đăng nhập và kết nối từ địa chỉ này, của MỌI người dùng — không riêng người đang xem."
        confirmLabel="Chặn"
        onConfirm={run}
      />
    </span>
  )
}
