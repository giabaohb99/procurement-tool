import type { VpnPeer } from '../types/vpn'

/** Loại máy để lọc màn Thiết bị — y ô lọc của trang Thiết bị webvpn. */
export type VpnPeerKind = 'all' | 'device' | 'server'
export type VpnPeerStatus = 'all' | 'online' | 'offline'

/** Giá trị "không lọc" của ô OS / Version (chuỗi rỗng là giá trị thật: máy NetBird không báo OS). */
export const VPN_PEER_ANY = '__all__'

export interface VpnPeerFilters {
  kind: VpnPeerKind
  status: VpnPeerStatus
  os: string
  version: string
  search: string
}

/** Mặc định như webvpn: chỉ xem Thiết bị, không lọc gì khác. */
export const VPN_PEER_DEFAULT_FILTERS: VpnPeerFilters = {
  kind: 'device',
  status: 'all',
  os: VPN_PEER_ANY,
  version: VPN_PEER_ANY,
  search: '',
}

export const VPN_PEER_KIND_OPTIONS: { value: VpnPeerKind; label: string }[] = [
  { value: 'all', label: 'Tất cả' },
  { value: 'device', label: 'Thiết bị' },
  { value: 'server', label: 'Máy chủ' },
]

export const VPN_PEER_STATUS_OPTIONS: { value: VpnPeerStatus; label: string }[] = [
  { value: 'all', label: 'Mọi trạng thái' },
  { value: 'online', label: 'Online' },
  { value: 'offline', label: 'Offline' },
]

/**
 * Lọc một thiết bị theo đủ bộ lọc của màn Thiết bị. Phần loại máy + từ khóa (tên đặt, tên máy, IP) là bản sao luật
 * `matchesPeerFilter` của webvpn (`web/src/features/netbird/peer-filters.ts`); trạng thái, OS, phiên bản là phần ERP
 * thêm (anh Được 07/12/2026: "có các bộ lọc đầy đủ nha").
 */
export function matchesVpnPeerFilters(peer: VpnPeer, filters: VpnPeerFilters): boolean {
  const { kind, status, os, version, search } = filters
  if (kind === 'server' && !peer.is_server) return false
  if (kind === 'device' && peer.is_server) return false
  if (status === 'online' && !peer.connected) return false
  if (status === 'offline' && peer.connected) return false
  if (os !== VPN_PEER_ANY && (peer.os ?? '') !== os) return false
  if (version !== VPN_PEER_ANY && (peer.version ?? '') !== version) return false
  const query = search.trim().toLowerCase()
  if (!query) return true
  return [peer.name, peer.hostname, peer.ip].some((field) => (field ?? '').toLowerCase().includes(query))
}

/** Lọc có đang khác mặc định không — để hiện nút Xóa lọc và câu "không có thiết bị nào khớp bộ lọc". */
export function isVpnPeerFiltered(filters: VpnPeerFilters): boolean {
  return (Object.keys(VPN_PEER_DEFAULT_FILTERS) as (keyof VpnPeerFilters)[]).some(
    (key) => filters[key].trim() !== VPN_PEER_DEFAULT_FILTERS[key],
  )
}

/** Danh sách lựa chọn cho ô OS / Version lấy từ chính dữ liệu đang có, bỏ trống, khử trùng, xếp chữ. */
export function collectVpnPeerOptions(peers: VpnPeer[] | undefined, field: 'os' | 'version'): string[] {
  const values = new Set((peers ?? []).map((p) => (p[field] ?? '').trim()).filter(Boolean))
  return [...values].sort((a, b) => a.localeCompare(b, 'vi', { numeric: true }))
}
