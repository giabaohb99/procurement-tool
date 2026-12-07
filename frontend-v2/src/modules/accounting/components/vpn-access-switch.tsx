import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { VPN_SYNC_STATE_CODE } from '@/shared/constants/statuses'
import { Switch } from '@/shared/ui/switch'
import { useSetVpnAccess, useVpnSyncMode } from '../hooks/use-vpn'

interface VpnAccessSwitchProps {
  remoteUserId: number
  serverId: number
  serverName: string
  personName: string
  allowed: boolean
  /** `sync_state` của ô (bộ mã `vpn_sync_state`); khác "đã khớp" = thay đổi trên ERP chưa sang webvpn. */
  syncState: number | undefined
}

/**
 * Công tắc quyền kết nối một máy chủ — dùng ở ma trận Quyền kết nối và trang chi tiết nhân sự (duoc-CR-805).
 *
 * Gạt = ghi vào ERP ngay (`PUT /api/vpn/access`), gửi lệnh sang webvpn ở nền; chấm vàng = chưa sang / webvpn chưa nhận.
 * Chế độ MỘT chiều (tắt "Đồng bộ hai chiều" ở Cấu hình) thì công tắc khóa — sửa quyền ở webvpn.
 * Chặn bấm chồng bằng `useRef` (đổi ngay trong tick), `disabled` chỉ để báo hiệu — luật bẫy biểu mẫu số 4 của v2.
 */
export function VpnAccessSwitch({ remoteUserId, serverId, serverName, personName, allowed, syncState }: VpnAccessSwitchProps) {
  const { can } = usePermission()
  const mutation = useSetVpnAccess()
  const busy = useRef(false)
  const [optimistic, setOptimistic] = useState<boolean | null>(null)
  const { data: mode } = useVpnSyncMode()
  const twoWay = Boolean(mode?.two_way)
  const canWrite = can('vpn_access', 'write') && twoWay
  const pending = syncState !== undefined && syncState !== VPN_SYNC_STATE_CODE.SYNCED
  const checked = optimistic ?? allowed

  const toggle = (next: boolean) => {
    if (busy.current) return
    busy.current = true
    setOptimistic(next)
    mutation.mutate(
      { remote_user_id: remoteUserId, server_id: serverId, allowed: next },
      {
        onSuccess: () => toast.success(`${next ? 'Đã bật' : 'Đã tắt'} quyền ${serverName} cho ${personName}, chờ gửi sang webvpn`),
        onError: (err) => toast.error(extractErrorMessage(err)),
        onSettled: () => {
          busy.current = false
          setOptimistic(null)
        },
      },
    )
  }

  return (
    <span
      className="inline-flex items-center gap-1.5"
      onClick={(e) => e.stopPropagation()}
      title={mode && !twoWay ? 'Đang đồng bộ một chiều (webvpn → ERP): sửa quyền ở webvpn, hoặc bật Hai chiều' : undefined}
    >
      <Switch
        checked={checked}
        disabled={!canWrite || mutation.isPending}
        onCheckedChange={toggle}
        aria-label={`Quyền ${serverName} của ${personName}`}
        className="cursor-pointer"
      />
      <span
        className={pending ? 'size-1.5 rounded-full bg-amber-500' : 'size-1.5'}
        title={pending ? 'Đã đổi trên ERP, chờ gửi sang webvpn' : undefined}
        aria-label={pending ? 'Chờ gửi sang webvpn' : undefined}
      />
    </span>
  )
}
