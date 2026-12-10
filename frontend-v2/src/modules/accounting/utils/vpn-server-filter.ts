import { VPN_ORG_KIND_CODE } from '@/shared/constants/statuses'
import { matchesVietnamese } from '@/shared/utils/vn-text'
import type { VpnServer } from '../types/vpn'
import { getVpnServerAddress } from './vpn-server-address'
import { VPN_FILTER_ALL } from './vpn-filter-options'

/** Ô Thiết bị: máy chủ đã gắn máy MISA (peer NetBird) hay chưa. */
export const VPN_PEER_FILTER = { LINKED: 'linked', UNLINKED: 'unlinked' } as const

/** Ô Phạm vi: máy chủ chưa gắn công ty / phòng ban nào. KHÔNG dùng `0` — đó là mốc "tất cả" (`VPN_FILTER_ALL`). */
export const VPN_SCOPE_NONE = 'none'

export interface VpnServerFilters {
  search: string
  /** Mã `vpn_active_status` dạng chuỗi, hoặc `VPN_FILTER_ALL`. */
  status: string
  /** `VPN_PEER_FILTER.*` hoặc `VPN_FILTER_ALL`. */
  peer: string
  /** Khóa `"<kind>-<id>"` của một phạm vi, `VPN_SCOPE_NONE`, hoặc `VPN_FILTER_ALL`. */
  scope: string
}

export const EMPTY_VPN_SERVER_FILTERS: VpnServerFilters = {
  search: '',
  status: VPN_FILTER_ALL,
  peer: VPN_FILTER_ALL,
  scope: VPN_FILTER_ALL,
}

/** Khóa của một phạm vi trong ô lọc — gồm cả LOẠI vì id công ty và id phòng ban là hai dải số riêng, có thể trùng nhau. */
export function getVpnScopeKey(scope: { kind: number; id: number }): string {
  return `${scope.kind}-${scope.id}`
}

/** Có ô lọc nào đang khác mặc định không (để bảng phân biệt "rỗng vì bộ lọc" với "chưa có máy chủ"). */
export function hasVpnServerFilters(f: VpnServerFilters): boolean {
  return (
    f.search.trim() !== '' ||
    f.status !== VPN_FILTER_ALL ||
    f.peer !== VPN_FILTER_ALL ||
    f.scope !== VPN_FILTER_ALL
  )
}

/**
 * Lọc danh sách máy chủ kế toán ngay tại trình duyệt (duoc-CR-806) — danh mục nhỏ, API trả đủ mọi dòng không phân trang
 * nên không cần lọc ở máy chủ. Các ô lọc AND với nhau. Tìm kiếm bỏ dấu, khớp tên · địa chỉ hiển thị · host · mọi tên miền
 * · mô tả.
 */
export function filterVpnServers(servers: VpnServer[], f: VpnServerFilters): VpnServer[] {
  return servers.filter((s) => {
    if (f.status !== VPN_FILTER_ALL && String(s.status) !== f.status) return false
    if (f.peer === VPN_PEER_FILTER.LINKED && !s.has_peer) return false
    if (f.peer === VPN_PEER_FILTER.UNLINKED && s.has_peer) return false
    if (f.scope === VPN_SCOPE_NONE && s.scopes.length > 0) return false
    if (
      f.scope !== VPN_FILTER_ALL &&
      f.scope !== VPN_SCOPE_NONE &&
      !s.scopes.some((o) => getVpnScopeKey(o) === f.scope)
    )
      return false
    return matchesVietnamese(
      [s.name, getVpnServerAddress(s), s.host, s.description, ...s.domains.map((d) => d.name)],
      f.search,
    )
  })
}

/**
 * Lựa chọn cho ô Phạm vi, gom từ chính các máy chủ đang có: công ty trước rồi phòng ban, mỗi nhóm xếp theo tên; nhãn
 * ghi rõ loại vì một công ty và một phòng ban có thể trùng tên. Thêm "Chưa phân loại" khi có máy chủ chưa gắn phạm vi.
 */
export function getVpnScopeFilterOptions(servers: VpnServer[]): { value: string; label: string }[] {
  const seen = new Map<string, { kind: number; name: string }>()
  for (const s of servers)
    for (const o of s.scopes) seen.set(getVpnScopeKey(o), { kind: o.kind, name: o.name })
  const options = [...seen.entries()]
    .sort(([, a], [, b]) => a.kind - b.kind || a.name.localeCompare(b.name, 'vi'))
    .map(([value, o]) => ({
      value,
      label: `${o.kind === VPN_ORG_KIND_CODE.COMPANY ? 'Công ty' : 'Phòng ban'}: ${o.name}`,
    }))
  if (servers.some((s) => s.scopes.length === 0)) {
    options.push({ value: VPN_SCOPE_NONE, label: 'Chưa phân loại phạm vi' })
  }
  return options
}
