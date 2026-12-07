import {
  VPN_APP_SESSION_STATUS_CODE,
  VPN_LOGOUT_REASON_CODE,
  VPN_SESSION_STATUS_CODE,
} from '@/shared/constants/statuses'
import type { VpnActivityEvent, VpnPerson, VpnPersonAppSession, VpnPersonSession } from '../types/vpn'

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
  /** Người làm — chỉ màn Hoạt động chung (nhiều người) mới có; trang chi tiết một người để trống. */
  person?: VpnPerson | null
  /** Id phiên kết nối BẢN GƯƠNG (dòng `connect`) — để nút Ngắt gọi `POST /api/vpn/sessions/{id}/kill`. */
  sessionId?: number
}

/**
 * Lấy id phiên bản gương từ khóa dòng Hoạt động (`connect-<id>`, `activity_service.py`). Khóa lạ / không phải dòng kết
 * nối / id không dương = `undefined` — thà không hiện nút Ngắt còn hơn ngắt nhầm phiên.
 */
export function parseVpnConnectSessionId(key: string | null | undefined): number | undefined {
  const match = /^connect-(\d+)$/.exec(key ?? '')
  const id = match ? Number(match[1]) : 0
  return Number.isSafeInteger(id) && id > 0 ? id : undefined
}

/** Dòng kết nối đang mở và biết id phiên — chỉ những dòng này mới có nút Ngắt. */
export function isVpnKillableItem(item: VpnActivityItem): item is VpnActivityItem & { sessionId: number } {
  return item.kind === 'connect' && item.tone === 'live' && typeof item.sessionId === 'number' && item.sessionId > 0
}

function connectTone(status: number): VpnActivityTone {
  return status === VPN_SESSION_STATUS_CODE.ACTIVE ? 'live' : status === VPN_SESSION_STATUS_CODE.KILLED ? 'alert' : 'done'
}

const CONNECT_VERB: Record<VpnActivityTone, string> = {
  live: 'Đang kết nối',
  alert: 'Bị buộc ngắt',
  done: 'Đã ngắt kết nối',
}

function connectItem(s: VpnPersonSession): VpnActivityItem {
  const tone = connectTone(s.status)
  return {
    key: `s-${s.id}`,
    kind: 'connect',
    tone,
    verb: CONNECT_VERB[tone],
    target: s.server_name,
    durationSeconds: s.duration_seconds,
    at: s.connected_at,
    ip: s.client_ip,
    device: s.device_name,
    sessionId: s.id,
  }
}

function logoutVerb(a: Pick<VpnPersonAppSession, 'logout_reason' | 'status'>): { verb: string; tone: VpnActivityTone } {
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

/**
 * Dòng của màn Hoạt động chung — máy chủ đã gộp và xếp sẵn (`GET /api/vpn/activity`), ở đây chỉ dịch sang cùng
 * khuôn hiển thị với trang chi tiết một người (cùng động từ, cùng màu chấm). GIỮ thứ tự máy chủ trả, không xếp lại.
 */
export function toVpnActivityItems(events: VpnActivityEvent[] | null | undefined): VpnActivityItem[] {
  return (events ?? []).map((e) => {
    const common = { key: e.key, at: e.at, ip: e.client_ip, device: e.device_name, person: e.person }
    if (e.kind === 'connect') {
      const tone = connectTone(e.status)
      return {
        ...common,
        kind: 'connect',
        tone,
        verb: CONNECT_VERB[tone],
        target: e.server_name,
        durationSeconds: e.duration_seconds,
        sessionId: parseVpnConnectSessionId(e.key),
      }
    }
    if (e.kind === 'login') {
      return { ...common, kind: 'login', tone: 'live', verb: 'Đăng nhập ứng dụng', target: '', durationSeconds: null }
    }
    return { ...common, kind: 'logout', ...logoutVerb(e), target: '', durationSeconds: null }
  })
}
