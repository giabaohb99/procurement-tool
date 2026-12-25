import { describe, expect, it } from 'vitest'

import { getUnlistedQty, groupStockBySite, sumPendingQty } from './scan-stock-breakdown'

describe('getUnlistedQty', () => {
  it('returns what the named parts leave out so the parts still add up to the total', () => {
    const pending = sumPendingQty([{ sub_kind: 2, qty: '25' }, { sub_kind: 2, qty: '5' }, { sub_kind: 1, qty: '60' }])
    expect(pending).toBe(30)
    expect(getUnlistedQty({ qty: '110', usable_qty: '60', defect_qty: '10' }, pending)).toBe(10)
  })

  it('does not invent a remainder from floating point noise or missing data', () => {
    expect(getUnlistedQty({ qty: '0.3', usable_qty: '0.1', defect_qty: '0.2' }, 0)).toBe(0)
    expect(getUnlistedQty(undefined, 0)).toBe(0)
  })
})

describe('groupStockBySite', () => {
  it('keeps every owner row under its warehouse and drops empty rows', () => {
    const sites = groupStockBySite([
      { site_id: 1, site_name: 'A', sub_kind: 1, company_id: 1, qty: '5' },
      { site_id: 2, site_name: 'B', sub_kind: 1, qty: '9' },
      { site_id: 1, site_name: 'A', sub_kind: 1, company_id: 2, qty: '7' },
      { site_id: 3, site_name: 'C', sub_kind: 1, qty: '0' },
    ])
    expect(sites.map((site) => [site.name, site.qty, site.rows.map((row) => row.qty)])).toEqual([['A', 12, ['7', '5']], ['B', 9, ['9']]])
  })

  it('keeps two warehouses with the same name apart', () => {
    expect(groupStockBySite([{ site_id: 1, site_name: 'A', qty: '1' }, { site_id: 2, site_name: 'A', qty: '1' }])).toHaveLength(2)
  })
})
