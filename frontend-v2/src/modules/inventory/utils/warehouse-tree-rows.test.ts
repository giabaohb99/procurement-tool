import { describe, expect, it } from 'vitest'

import {
  buildWarehouseListRows,
  DEFAULT_WAREHOUSE_LIST_FILTERS,
  findSite,
  isFilteringWarehouses,
  listProvinces,
  SYSTEM_KIND_FILTER,
} from './warehouse-tree-rows'
import { TREE } from './warehouse-site-fixture'

const codes = (filters = DEFAULT_WAREHOUSE_LIST_FILTERS) =>
  buildWarehouseListRows(TREE, filters).map((row) => (row.kind === 'total' ? row.total.code : row.site.code))

describe('warehouse list rows', () => {
  it('pins the total warehouse first and the two system warehouses last', () => {
    expect(codes()).toEqual(['KHOTONG', 'AGRI', 'DEGOCT', 'VANCHUYEN', 'KHOCANG'])
  })

  it('keeps the pinned rows when a filter matches nothing', () => {
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, q: 'không có kho này' })).toEqual(['KHOTONG', 'VANCHUYEN', 'KHOCANG'])
  })

  it('matches without accents and on sub warehouse codes', () => {
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, q: 'can tho' })).toContain('DEGOCT')
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, q: 'vtbbdego' })).toContain('DEGOCT')
  })

  it('shows inactive warehouses only when asked', () => {
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, status: 'off' })).toContain('CU')
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, status: 'all' })).toEqual([
      'KHOTONG',
      'AGRI',
      'DEGOCT',
      'CU',
      'VANCHUYEN',
      'KHOCANG',
    ])
  })

  it('filters by type, company, province and short items', () => {
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, kind: '2' })).toContain('AGRI')
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, kind: '2' })).not.toContain('DEGOCT')
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, companyId: '5' })).not.toContain('DEGOCT')
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, province: 'Long An' })).not.toContain('DEGOCT')
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, shortOnly: true })).not.toContain('AGRI')
    //  Lọc *Hệ thống* thì chỉ còn dòng ghim.
    expect(codes({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, kind: SYSTEM_KIND_FILTER })).toEqual(['KHOTONG', 'VANCHUYEN', 'KHOCANG'])
  })

  it('knows when a filter is on, lists provinces from data, finds system sites too', () => {
    expect(isFilteringWarehouses(DEFAULT_WAREHOUSE_LIST_FILTERS)).toBe(false)
    expect(isFilteringWarehouses({ ...DEFAULT_WAREHOUSE_LIST_FILTERS, q: 'a' })).toBe(true)
    expect(listProvinces(TREE)).toEqual(['Cần Thơ', 'Long An'])
    expect(findSite(TREE, 95)?.code).toBe('KHOCANG')
    expect(findSite(TREE, 999)).toBeUndefined()
    expect(buildWarehouseListRows(undefined, DEFAULT_WAREHOUSE_LIST_FILTERS)).toEqual([])
  })
})
