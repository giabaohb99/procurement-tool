import { VPN_SYNC_STATE_CODE } from '@/shared/constants/statuses'
import type { VpnAccessPush } from '../types/vpn'

/** Mã webvpn trả khi cấp quyền cho người ngoài phạm vi pháp nhân / phòng ban của máy chủ. */
export const VPN_OUT_OF_SCOPE_CODE = 'out_of_scope_grant'

export type VpnAccessPushOutcome =
  | { kind: 'success' | 'error' | 'warning'; message: string }
  /** Hỏi lại người có quyền duyệt rồi gửi lần hai kèm `allow_out_of_scope`. */
  | { kind: 'confirm-out-of-scope'; message: string }

interface VpnAccessPushContext {
  allowed: boolean
  serverName: string
  personName: string
  /** Người gạt có `vpn_access.approve` không. */
  canApprove: boolean
  /** Lượt này ĐÃ gửi kèm `allow_out_of_scope` — bị từ chối nữa thì báo lỗi, không hỏi lại vòng vòng. */
  forcedOutOfScope: boolean
}

/**
 * Đọc `push` của `PUT /api/vpn/access` thành việc giao diện phải làm (duoc-CR-805): `applied` / `skipped` = báo xong,
 * `rejected` vì ngoài phạm vi = hỏi lại nếu người gạt có quyền duyệt, `rejected` khác = báo lỗi kèm lý do của webvpn,
 * `failed` = đã lưu ở ERP nhưng chưa sang được webvpn (vòng định kỳ sẽ gửi lại).
 */
export function decideVpnAccessPush(push: VpnAccessPush | null | undefined, ctx: VpnAccessPushContext): VpnAccessPushOutcome {
  const done = `${ctx.allowed ? 'Đã bật' : 'Đã tắt'} quyền ${ctx.serverName} cho ${ctx.personName}`
  if (!push || push.status === 'applied' || push.status === 'skipped') return { kind: 'success', message: done }
  if (push.status === 'failed') {
    return { kind: 'warning', message: 'Đã lưu, chưa gửi được sang webvpn — hệ thống sẽ gửi lại' }
  }
  const reason = push.message?.trim() || push.code || 'không rõ lý do'
  if (push.code === VPN_OUT_OF_SCOPE_CODE && ctx.allowed && ctx.canApprove && !ctx.forcedOutOfScope) {
    return {
      kind: 'confirm-out-of-scope',
      message: `Người này ngoài phạm vi pháp nhân / phòng ban của máy chủ ${ctx.serverName}. Vẫn cấp quyền?`,
    }
  }
  return { kind: 'error', message: `Webvpn từ chối: ${reason}` }
}

export interface VpnSyncDot {
  tone: 'pending' | 'rejected'
  label: string
}

/**
 * Chấm cạnh công tắc: vàng = đổi trên ERP chưa sang / chưa gửi được webvpn, đỏ = webvpn từ chối lần đổi gần nhất (ô đã
 * trả về giá trị cũ). Đã khớp hoặc chưa có ô = không chấm.
 */
export function getVpnSyncDot(syncState: number | null | undefined): VpnSyncDot | null {
  if (syncState === VPN_SYNC_STATE_CODE.PUSH_REJECTED) {
    return { tone: 'rejected', label: 'Webvpn đã từ chối lần đổi gần nhất' }
  }
  if (syncState === VPN_SYNC_STATE_CODE.PENDING_PUSH || syncState === VPN_SYNC_STATE_CODE.PUSH_FAILED) {
    return { tone: 'pending', label: 'Chờ gửi sang webvpn' }
  }
  return null
}
