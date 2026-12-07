import { describe, expect, it } from 'vitest'

import { sortVpnPersonAccess } from './vpn-person-access-order'

const item = (server_id: number, server_name: string, allowed: boolean) => ({
  server_id,
  server_name,
  allowed,
  granted_at: '',
  sync_state: 0,
})

describe('sortVpnPersonAccess', () => {
  const access = [
    item(1, 'MISA 1444', false),
    item(2, 'MISA 1433', true),
    item(3, 'Kho Bình Dương', false),
    item(4, 'Kế toán HN', true),
  ]

  it('puts the live server first, then allowed, then the rest, each group by name', () => {
    const names = sortVpnPersonAccess(access, new Set(['Kho Bình Dương'])).map((a) => a.server_name)
    expect(names).toEqual(['Kho Bình Dương', 'Kế toán HN', 'MISA 1433', 'MISA 1444'])
  })

  it('does not mutate the source array', () => {
    const before = access.map((a) => a.server_id)
    sortVpnPersonAccess(access, new Set())
    expect(access.map((a) => a.server_id)).toEqual(before)
  })

  it('filters by name ignoring case and surrounding spaces', () => {
    expect(sortVpnPersonAccess(access, new Set(), '  misa ').map((a) => a.server_id)).toEqual([
      2, 1,
    ])
  })

  it('returns an empty list for an empty input or a search with no match', () => {
    expect(sortVpnPersonAccess([], new Set(['x']))).toEqual([])
    expect(sortVpnPersonAccess(access, new Set(), 'không có')).toEqual([])
  })

  it('keeps a stable order for servers with the same name', () => {
    const dupes = [item(9, 'A', false), item(3, 'A', false)]
    expect(sortVpnPersonAccess(dupes, new Set()).map((a) => a.server_id)).toEqual([3, 9])
  })
})
