import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Switch } from '@/shared/ui/switch'
import { cn } from '@/shared/utils/cn'
import { useSetVpnAccess, useVpnSyncMode } from '../hooks/use-vpn'
import { decideVpnAccessPush, getVpnSyncDot } from '../utils/vpn-access-push'

interface VpnAccessSwitchProps {
  remoteUserId: number
  serverId: number
  serverName: string
  personName: string
  allowed: boolean
  /** `sync_state` của ô (bộ mã `vpn_sync_state`); khác "đã khớp" = thay đổi trên ERP chưa sang / bị webvpn từ chối. */
  syncState: number | undefined
}

/**
 * Công tắc quyền kết nối một máy chủ — dùng ở ma trận Quyền kết nối và trang chi tiết nhân sự (duoc-CR-805).
 *
 * Gạt = ghi ERP rồi gửi NGAY sang webvpn (`PUT /api/vpn/access`), đọc `push` để báo: áp xong / bị từ chối (kèm lý do) /
 * chưa gửi được (hệ thống gửi lại). Người ngoài phạm vi máy chủ thì người có quyền duyệt được hỏi lại rồi gửi lần hai
 * kèm `allow_out_of_scope`. Chấm vàng = chờ gửi, chấm đỏ = webvpn từ chối lần đổi gần nhất.
 * Chế độ MỘT chiều (tắt "Đồng bộ hai chiều" ở Cấu hình) thì công tắc khóa — sửa quyền ở webvpn.
 * Chặn bấm chồng bằng `useRef` (đổi ngay trong tick), `disabled` chỉ để báo hiệu — luật bẫy biểu mẫu số 4 của v2.
 * Lỗi HTTP (409 / 404 / 403) đã có `httpClient` tự toast nên ở đây không toast lại.
 */
export function VpnAccessSwitch({ remoteUserId, serverId, serverName, personName, allowed, syncState }: VpnAccessSwitchProps) {
  const { can } = usePermission()
  const mutation = useSetVpnAccess()
  const busy = useRef(false)
  const [optimistic, setOptimistic] = useState<boolean | null>(null)
  const { data: mode } = useVpnSyncMode()
  const twoWay = Boolean(mode?.two_way)
  const canWrite = can('vpn_access', 'write') && twoWay
  const canApprove = can('vpn_access', 'approve')
  const dot = getVpnSyncDot(syncState)
  const checked = optimistic ?? allowed

  const toggle = async (next: boolean) => {
    if (busy.current) return
    busy.current = true
    setOptimistic(next)
    const base = { remote_user_id: remoteUserId, server_id: serverId, allowed: next }
    const ctx = { allowed: next, serverName, personName, canApprove }
    try {
      const first = await mutation.mutateAsync(base)
      let outcome = decideVpnAccessPush(first.push, { ...ctx, forcedOutOfScope: false })
      if (outcome.kind === 'confirm-out-of-scope') {
        const ok = await confirm({
          title: 'Cấp quyền ngoài phạm vi',
          message: outcome.message,
          confirmLabel: 'Vẫn cấp quyền',
          tone: 'default',
        })
        if (!ok) return
        const second = await mutation.mutateAsync({ ...base, allow_out_of_scope: true })
        outcome = decideVpnAccessPush(second.push, { ...ctx, forcedOutOfScope: true })
      }
      if (outcome.kind === 'success') toast.success(outcome.message)
      else if (outcome.kind === 'warning') toast.warning(outcome.message)
      else toast.error(outcome.message)
    } catch {
      //  Lỗi HTTP: `httpClient` đã toast câu của máy chủ.
    } finally {
      busy.current = false
      setOptimistic(null)
    }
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
        onCheckedChange={(next) => void toggle(next)}
        aria-label={`Quyền ${serverName} của ${personName}`}
        className="cursor-pointer"
      />
      <span
        className={cn(
          'size-1.5 rounded-full',
          dot?.tone === 'pending' && 'bg-amber-500',
          dot?.tone === 'rejected' && 'bg-destructive',
        )}
        title={dot?.label}
        aria-label={dot?.label}
        role={dot ? 'img' : undefined}
      />
    </span>
  )
}
