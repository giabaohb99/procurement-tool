import {
  VPN_APP_SESSION_STATUS_CODE,
  VPN_LOGOUT_REASON_CODE,
  VPN_SESSION_STATUS_CODE,
} from '@/shared/constants/statuses'
import type { VpnPersonAppSession, VpnPersonSession } from '../types/vpn'

/** Sắc thái chấm màu của một dòng hoạt động — y như webvpn: xanh = đang / vào, đỏ = bị ngắt / mất kết nối, xám = đã kết thúc. */
export type VpnActivityTone = 'live' | 'alert' | 'done'

export type VpnActivityKind = 'connect' | 'login' | 'logout'

export interface VpnActivityItem {
  key: string
  kind: VpnActivityKind
  tone: VpnActivityTone
  /** Động từ đứng ĐẦU dòng (webvpn: khác biệt đặt ở 2-3 chữ đầu để đọc lướt vẫn phân biệt được). */
  verb: string
  /** Máy chủ (dòng kết nối) — in đậm sau động từ. */
  target: string
  durationSeconds: number | null
  at: string
  ip: string
  device: string
}

function connectItem(s: VpnPersonSession): VpnActivityItem {
  const tone: VpnActivityTone =
    s.status === VPN_SESSION_STATUS_CODE.ACTIVE ? 'live' : s.status === VPN_SESSION_STATUS_CODE.KILLED ? 'alert' : 'done'
  const verb = tone === 'live' ? 'Đang kết nối' : tone === 'alert' ? 'Bị buộc ngắt' : 'Đã ngắt kết nối'
  return {
    key: `s-${s.id}`,
    kind: 'connect',
    tone,
    verb,
    target: s.server_name,
    durationSeconds: s.duration_seconds,
    at: s.connected_at,
    ip: s.client_ip,
    device: s.device_name,
  }
}

function logoutVerb(a: VpnPersonAppSession): { verb: string; tone: VpnActivityTone } {
  if (a.logout_reason === VPN_LOGOUT_REASON_CODE.LOST_CONNECTION || a.status === VPN_APP_SESSION_STATUS_CODE.LOST) {
    return { verb: 'Đăng xuất do mất kết nối', tone: 'alert' }
  }
  if (a.logout_reason === VPN_LOGOUT_REASON_CODE.APP_EXIT) return { verb: 'Thoát ứng dụng', tone: 'done' }
  return { verb: 'Đăng xuất ứng dụng', tone: 'done' }
}

/**
 * Gộp phiên kết nối máy chủ + phiên app thành MỘT dòng thời gian, mới nhất lên đầu (khuôn "Hoạt động" của webvpn).
 * Một phiên app sinh hai dòng: đăng nhập, và đăng xuất nếu đã thoát. Dòng thiếu mốc giờ xuống cuối, không làm vỡ thứ tự.
 */
export function buildVpnActivity(
  sessions: VpnPersonSession[] | null | undefined,
  appSessions: VpnPersonAppSession[] | null | undefined,
): VpnActivityItem[] {
  const items: VpnActivityItem[] = (sessions ?? []).map(connectItem)
  for (const a of appSessions ?? []) {
    items.push({
      key: `a-in-${a.id}`,
      kind: 'login',
      tone: 'live',
      verb: 'Đăng nhập ứng dụng',
      target: '',
      durationSeconds: null,
      at: a.logged_in_at,
      ip: a.client_ip,
      device: a.device_name,
    })
    if (a.logged_out_at) {
      items.push({
        key: `a-out-${a.id}`,
        kind: 'logout',
        ...logoutVerb(a),
        target: '',
        durationSeconds: null,
        at: a.logged_out_at,
        ip: a.client_ip,
        device: a.device_name,
      })
    }
  }
  const time = (s: string) => (s ? Date.parse(s) || 0 : 0)
  return items.sort((x, y) => time(y.at) - time(x.at))
}
