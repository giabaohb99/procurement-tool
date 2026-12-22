import { describe, expect, it } from 'vitest'

import { buildSiteFilterOptions, pickFilterSites, pickTotalWarehouses, sitesFromColumns } from './site-filter'

const base = { is_active: true, is_group: false, uses_stock_ledger: true, warehouse_type: 0, sub_kind: 0, parent_id: null as number | null }
const site = (id: number, name: string, warehouse_type: number, extra = {}) => ({
  ...base, id, name, code: `K${id}`, level: 1, warehouse_type, is_group: true, uses_stock_ledger: false, parent_id: 1, ...extra,
})
const bin = (id: number, parent_id: number, name: string, sub_kind: number) => ({ ...base, id, name, code: `N${id}`, level: 2, parent_id, sub_kind })

const TOTAL = { ...base, id: 1, name: 'Kho tổng', code: 'KHOTONG', level: 0, is_group: true, uses_stock_ledger: false }
const ALL = [
  TOTAL,
  site(10, 'Dego Cần Thơ', 1, { alias: 'CÔNG TY DEGO, Kho Trà Nóc' }),
  bin(11, 10, 'Nguyên liệu', 1),
  bin(12, 10, 'Bao bì', 1),
  bin(13, 10, 'Chờ hủy', 4),
  site(20, 'Agrifuture', 2),
  bin(21, 20, 'Agrifuture', 1),
  site(30, 'Đang vận chuyển', 4),
  site(40, 'Kho Bình Dương', 1, { is_active: false }),
  { ...base, id: 50, name: 'Kho cũ', code: 'CU', level: 2 },
  { ...base, id: 51, name: 'Kho không sổ', code: 'KS', level: 2, uses_stock_ledger: false },
]

describe('Warehouse filter of the inventory module (LOC-KHO)', () => {
  it('lists each physical site once, no bin and no total warehouse', () => {
    expect(pickFilterSites(ALL).map((w) => w.id)).toEqual([10, 20, 30, 40, 50])
  })

  it('groups by warehouse type, stopped sites last, and finds a site by its old name', () => {
    const options = buildSiteFilterOptions(pickFilterSites(ALL), '', ALL)
    expect(options.map((o) => [o.label, o.group])).toEqual([
      ['Dego Cần Thơ', 'Nhà máy'],
      ['Agrifuture', 'Nơi gia công'],
      ['Đang vận chuyển', 'Đang vận chuyển'],
      ['Kho cũ', 'Kho chưa xếp ba cấp'],
      ['Kho Bình Dương', 'Kho ngừng dùng'],
    ])
    expect(options[0].keywords).toContain('Kho Trà Nóc')
    expect(options.some((o) => o.label.includes('(kho tổng)'))).toBe(false)
  })

  it('keeps a bin from an old link readable instead of passing it off as the whole site', () => {
    const labelOf = (value: string) => buildSiteFilterOptions(pickFilterSites(ALL), value, ALL)[0].label
    expect(labelOf('12')).toBe('Dego Cần Thơ › Bao bì')
    //  Ngăn Dùng được trùng tên kho.
    expect(labelOf('21')).toBe('Agrifuture › Dùng được')
    expect(labelOf('1')).toBe('Kho tổng')
    expect(labelOf('999')).toBe('Kho #999')
  })

  it('does not group matrix sites when the catalogue is not readable', () => {
    const columns = [{ id: 10, name: 'Dego Cần Thơ' }, { id: 20, name: 'Agrifuture', code: 'AGRI' }]
    expect(buildSiteFilterOptions(sitesFromColumns(columns, []), '').every((o) => o.group === undefined)).toBe(true)
    expect(buildSiteFilterOptions(sitesFromColumns(columns, ALL), '').map((o) => o.group)).toEqual(['Nhà máy', 'Nơi gia công'])
  })

  it('offers the total warehouse only through its own helper', () => {
    expect(pickTotalWarehouses(ALL).map((w) => w.id)).toEqual([1])
  })
})
