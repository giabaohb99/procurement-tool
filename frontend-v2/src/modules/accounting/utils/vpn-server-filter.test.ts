import { describe, expect, it } from 'vitest'

import type { VpnServer, VpnServerScope } from '../types/vpn'
import {
  EMPTY_VPN_SERVER_FILTERS,
  VPN_PEER_FILTER,
  VPN_SCOPE_NONE,
  filterVpnServers,
  getVpnScopeFilterOptions,
  hasVpnServerFilters,
} from './vpn-server-filter'

const scope = (kind: number, id: number, name: string): VpnServerScope => ({
  kind,
  id,
  name,
  kind_label: kind === 1 ? 'Công ty' : 'Phòng ban',
  code: name,
})

function server(id: number, patch: Partial<VpnServer> = {}): VpnServer {
  return {
    id,
    remote_id: id,
    name: `MISA ${id}`,
    host: `10.0.0.${id}`,
    port: 1433,
    status: 1,
    status_label: 'Đang dùng',
    description: '',
    has_peer: true,
    netbird_peer_id: '',
    domains: [],
    scopes: [],
    allowed_count: 0,
    active_session_count: 0,
    sync_state: 0,
    synced_at: '',
    ...patch,
  }
}

const ids = (list: VpnServer[]) => list.map((s) => s.id)

describe('filterVpnServers', () => {
  const a = server(1, {
    name: 'Kế toán Dược',
    domains: [{ id: 1, name: 'misa-duoc.vpn', is_primary: true, is_auto: false }],
    scopes: [scope(1, 5, 'DEGO Holding')],
  })
  const b = server(2, {
    status: 2,
    status_label: 'Ngừng',
    has_peer: false,
    scopes: [scope(2, 5, 'Kế toán')],
  })
  const c = server(3)
  const all = [a, b, c]

  it('returns everything with the default filters', () => {
    expect(ids(filterVpnServers(all, EMPTY_VPN_SERVER_FILTERS))).toEqual([1, 2, 3])
  })

  it('searches without diacritics across name, domain and host', () => {
    expect(
      ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, search: 'ke toan duoc' })),
    ).toEqual([1])
    expect(
      ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, search: 'MISA-DUOC' })),
    ).toEqual([1])
    expect(ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, search: '10.0.0.3' }))).toEqual(
      [3],
    )
    expect(ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, search: '   ' }))).toEqual([
      1, 2, 3,
    ])
  })

  it('filters by status and by device link', () => {
    expect(ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, status: '2' }))).toEqual([2])
    expect(
      ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, peer: VPN_PEER_FILTER.UNLINKED })),
    ).toEqual([2])
    expect(
      ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, peer: VPN_PEER_FILTER.LINKED })),
    ).toEqual([1, 3])
  })

  // Công ty id 5 và phòng ban id 5 là hai thứ khác nhau: lọc theo id trần thì chọn công ty lại ra cả máy của phòng ban.
  it('keeps company and department scopes apart even when their ids collide', () => {
    expect(ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, scope: '1-5' }))).toEqual([1])
    expect(ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, scope: '2-5' }))).toEqual([2])
  })

  it('finds servers that have no scope yet', () => {
    expect(
      ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, scope: VPN_SCOPE_NONE })),
    ).toEqual([3])
  })

  it('combines filters with AND', () => {
    expect(
      ids(filterVpnServers(all, { ...EMPTY_VPN_SERVER_FILTERS, status: '1', scope: '2-5' })),
    ).toEqual([])
  })

  it('handles an empty list', () => {
    expect(filterVpnServers([], { ...EMPTY_VPN_SERVER_FILTERS, search: 'x' })).toEqual([])
  })
})

describe('getVpnScopeFilterOptions', () => {
  it('lists companies before departments, dedupes, labels the kind and adds the unscoped option last', () => {
    const list = [
      server(1, { scopes: [scope(2, 9, 'Kế toán'), scope(1, 5, 'DEGO Holding')] }),
      server(2, { scopes: [scope(1, 5, 'DEGO Holding')] }),
      server(3),
    ]
    expect(getVpnScopeFilterOptions(list)).toEqual([
      { value: '1-5', label: 'Công ty: DEGO Holding' },
      { value: '2-9', label: 'Phòng ban: Kế toán' },
      { value: VPN_SCOPE_NONE, label: 'Chưa phân loại phạm vi' },
    ])
  })

  it('omits the unscoped option when every server has a scope', () => {
    expect(getVpnScopeFilterOptions([server(1, { scopes: [scope(1, 1, 'X')] })])).toEqual([
      { value: '1-1', label: 'Công ty: X' },
    ])
  })
})

describe('hasVpnServerFilters', () => {
  it('ignores a whitespace-only search', () => {
    expect(hasVpnServerFilters({ ...EMPTY_VPN_SERVER_FILTERS, search: '  ' })).toBe(false)
    expect(hasVpnServerFilters({ ...EMPTY_VPN_SERVER_FILTERS, peer: VPN_PEER_FILTER.LINKED })).toBe(
      true,
    )
  })
})
