import type { VpnPeer, VpnServer, VpnServerDomain, VpnServerUpdateBody } from '../types/vpn'

/** Ô nhập thẻ Thông tin ở trang chi tiết máy chủ — `port` giữ dạng chuỗi như người gõ, `peerId` rỗng = chưa gắn. */
export interface VpnServerInfoValues {
  name: string
  peerId: string
  host: string
  port: string
  description: string
}

export function vpnServerToInfo(server: VpnServer): VpnServerInfoValues {
  return {
    name: server.name,
    peerId: server.netbird_peer_id ?? '',
    host: server.host,
    port: server.port ? String(server.port) : '',
    description: server.description ?? '',
  }
}

/** Câu lỗi đầu tiên của thẻ Thông tin, rỗng = hợp lệ. Trần 255 khớp schema backend. */
export function validateVpnServerInfo(v: VpnServerInfoValues): string {
  if (!v.name.trim()) return 'Nhập tên máy chủ.'
  if (v.name.trim().length > 255) return 'Tên máy chủ tối đa 255 ký tự.'
  if (!v.host.trim()) return 'Nhập địa chỉ (IP hoặc tên máy).'
  if (v.host.trim().length > 255) return 'Địa chỉ tối đa 255 ký tự.'
  if (/[:,\s]/.test(v.host.trim())) return 'Địa chỉ không chứa cổng hay dấu cách — cổng nhập ở ô Cổng SQL.'
  const port = v.port.trim()
  if (port && (!/^\d+$/.test(port) || Number(port) < 1 || Number(port) > 65535)) {
    return 'Cổng phải là số nguyên từ 1 đến 65535.'
  }
  if (v.description.trim().length > 255) return 'Ghi chú tối đa 255 ký tự.'
  return ''
}

/** Thân PATCH chỉ gồm trường đã đổi — `{}` = không đổi gì (nút Lưu tắt). Cổng để trống thì không gửi (webvpn giữ cũ). */
export function toVpnServerInfoBody(v: VpnServerInfoValues, before: VpnServerInfoValues): VpnServerUpdateBody {
  const body: VpnServerUpdateBody = {}
  if (v.name.trim() !== before.name.trim()) body.name = v.name.trim()
  if (v.peerId !== before.peerId) body.netbird_peer_id = v.peerId
  if (v.host.trim() !== before.host.trim()) body.host = v.host.trim()
  if (v.port.trim() !== before.port.trim() && v.port.trim()) body.port = Number(v.port.trim())
  if (v.description.trim() !== before.description.trim()) body.description = v.description.trim()
  return body
}

/** Nhãn một thiết bị trong ô chọn: "TuriniPC · 100.85.220.34 · online" — như ô Thiết bị của webvpn. */
export function getVpnPeerLabel(peer: VpnPeer): string {
  return [peer.name || peer.hostname || peer.id, peer.ip, peer.connected ? 'online' : 'offline'].filter(Boolean).join(' · ')
}

/**
 * Đuôi vùng DNS (`vpn.degoholding.vn`) suy từ tên miền đã có của máy: tên miền = `<nhãn>.<vùng>` và nhãn không có dấu
 * chấm. Máy chưa có tên miền nào thì trả rỗng — giao diện nói "webvpn tự ghép đuôi" thay vì đoán.
 */
export function getVpnDnsZone(domains: VpnServerDomain[] | undefined): string {
  const sample = (domains ?? []).find((d) => d.name.includes('.'))
  return sample ? sample.name.slice(sample.name.indexOf('.') + 1) : ''
}
