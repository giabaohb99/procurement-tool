import { describe, expect, it } from 'vitest'

import { buildIssueTiles, buildSameCoreTiles, formatShare } from './product-report-tiles'

describe('product report tiles (duoc-CR-915)', () => {
  it('never rounds a remaining part away or up to everything', () => {
    expect(formatShare(0, 0)).toBe('0%')
    expect(formatShare(1, 5000)).toBe('dưới 1%')
    expect(formatShare(4999, 5000)).toBe('99%')
    expect(formatShare(5000, 5000)).toBe('100%')
  })

  it('splits the scanned products into ready and missing', () => {
    const tiles = buildIssueTiles('readiness', { scanned: 200, affected: 150, departments: [], issue_counts: [{ issues: 1, count: 40 }, { issues: 2, count: 110 }] })
    expect(tiles.map((t) => t.value)).toEqual(['200', '50', '150', '40'])
    expect(tiles[1].label).toBe('Đủ điều kiện lên đơn (25%)')
  })

  it('shows zeros before any data arrives', () => {
    expect(buildIssueTiles('cleanup').every((t) => t.value === '0' && t.tone === undefined)).toBe(true)
    expect(buildSameCoreTiles().every((t) => t.value === '0')).toBe(true)
  })
})
