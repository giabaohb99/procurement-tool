import { describe, expect, it } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import {
  buildSiteOptions,
  effectiveSourceKind,
  isDefectOrScrapKind,
  isSameSiteReason,
  siteHasBin,
  siteValueOf,
  sourceBinKinds,
  sourceStockWarehouseId,
} from './doc-bin'

//  Kho ba cấp dựng tay: 10 Dego Cần Thơ (Nhà máy) có ngăn Dùng được 11, Lỗi 12, Chờ hủy 13, Giữ hộ 14; 20 Agrifuture (Nơi gia
//  công) chỉ có ngăn Dùng được 21; 30 kho cũ chưa xếp cấp; 40 Cảng Cát Lái.
const site = (id: number, name: string, warehouse_type: number, extra = {}) => ({
  id,
  name,
  code: name.toUpperCase().replace(/\s+/g, ''),
  level: 1,
  parent_id: null,
  warehouse_type,
  sub_kind: 0,
  is_active: true,
  uses_stock_ledger: false,
  is_group: true,
  ...extra,
})
const bin = (id: number, parent_id: number, sub_kind: number, extra = {}) => ({
  id,
  name: `ngăn ${id}`,
  code: `N${id}`,
  level: 2,
  parent_id,
  warehouse_type: 0,
  sub_kind,
  is_active: true,
  uses_stock_ledger: true,
  is_group: false,
  ...extra,
})
const WAREHOUSES = [
  site(10, 'Dego Cần Thơ', 1, { alias: 'Kho NM Cần Thơ' }),
  bin(11, 10, 1),
  bin(12, 10, 3),
  bin(13, 10, 5),
  bin(14, 10, 4),
  site(20, 'Agrifuture', 2),
  bin(21, 20, 1),
  { ...bin(30, 0, 0), parent_id: null, level: 2, name: 'Kho cũ' },
  site(40, 'Cảng Cát Lái', 5),
]

describe('buildSiteOptions', () => {
  it('orders groups factory, processor, trading, port, then unclassified and legacy last', () => {
    const options = buildSiteOptions([WAREHOUSES[8], WAREHOUSES[7], WAREHOUSES[5], WAREHOUSES[0]])
    expect(options.map((o) => o.group)).toEqual(['Nhà máy', 'Nơi gia công', 'Kho cảng', 'Kho chưa xếp ba cấp'])
  })

  it('puts the old name into the hint so typing it still finds the site', () => {
    const [option] = buildSiteOptions([WAREHOUSES[0]])
    expect(option.hint).toContain('tên cũ: Kho NM Cần Thơ')
  })

  it('hides an old name that is a company name but keeps it searchable (N11, demo 21/12)', () => {
    const [option] = buildSiteOptions([site(10, 'Dego Cần Thơ', 1, { alias: 'CÔNG TY TNHH DEGO HOLDING' })])
    expect(option.hint).not.toContain('tên cũ')
    expect(option.keywords).toContain('CÔNG TY TNHH DEGO HOLDING')
    const [cty] = buildSiteOptions([site(10, 'Dego Cần Thơ', 1, { alias: 'Kho NM Cần Thơ, Cty Dego Holding' })])
    expect(cty.hint).toContain('tên cũ: Kho NM Cần Thơ')
    expect(cty.hint).not.toContain('Cty')
  })

  it('returns an empty list for an empty catalogue', () => {
    expect(buildSiteOptions([])).toEqual([])
  })
})

describe('siteValueOf', () => {
  it('shows the physical site of a draft saved on a bin', () => {
    expect(siteValueOf(12, WAREHOUSES)).toBe(10)
  })

  it('keeps a site or a legacy warehouse as is, and null stays null', () => {
    expect(siteValueOf(10, WAREHOUSES)).toBe(10)
    expect(siteValueOf(30, WAREHOUSES)).toBe(30)
    expect(siteValueOf(null, WAREHOUSES)).toBeNull()
    expect(siteValueOf(999, WAREHOUSES)).toBe(999)
  })
})

describe('sourceBinKinds', () => {
  it('lists usable and defect but never held, and scrap only for an adjustment', () => {
    expect(sourceBinKinds(10, WAREHOUSES, STOCK_DOC_TYPE_CODE.ISSUE)).toEqual([1, 3])
    expect(sourceBinKinds(10, WAREHOUSES, STOCK_DOC_TYPE_CODE.ADJUSTMENT)).toEqual([1, 3, 5])
  })

  it('lists only the bins the site really has', () => {
    expect(sourceBinKinds(20, WAREHOUSES, STOCK_DOC_TYPE_CODE.ISSUE)).toEqual([1])
  })

  it('ignores an inactive bin and an unknown site', () => {
    const withInactive = [...WAREHOUSES, bin(22, 20, 3, { is_active: false })]
    expect(sourceBinKinds(20, withInactive, STOCK_DOC_TYPE_CODE.ISSUE)).toEqual([1])
    expect(sourceBinKinds(null, WAREHOUSES, STOCK_DOC_TYPE_CODE.ISSUE)).toEqual([])
  })
})

describe('siteHasBin', () => {
  it('tells when the reason asks for a bin the site lacks', () => {
    expect(siteHasBin(10, 3, WAREHOUSES)).toBe(true)
    expect(siteHasBin(20, 3, WAREHOUSES)).toBe(false)
    expect(siteHasBin(null, 1, WAREHOUSES)).toBe(false)
  })
})

describe('reason bins', () => {
  it('a transfer whose reason fixes the target bin stays inside one site', () => {
    expect(isSameSiteReason({ from_sub_kind: 1, to_sub_kind: 3 }, STOCK_DOC_TYPE_CODE.TRANSFER)).toBe(true)
    expect(isSameSiteReason({ from_sub_kind: null, to_sub_kind: null }, STOCK_DOC_TYPE_CODE.TRANSFER)).toBe(false)
    expect(isSameSiteReason({ from_sub_kind: 1, to_sub_kind: 3 }, STOCK_DOC_TYPE_CODE.ISSUE)).toBe(false)
    expect(isSameSiteReason(undefined, STOCK_DOC_TYPE_CODE.TRANSFER)).toBe(false)
  })

  it('the reason bin wins over the picked one; nothing picked falls back to usable', () => {
    expect(effectiveSourceKind({ from_sub_kind: 5, to_sub_kind: null }, 3)).toBe(5)
    expect(effectiveSourceKind({ from_sub_kind: null, to_sub_kind: null }, 3)).toBe(3)
    expect(effectiveSourceKind(null, null)).toBe(1)
  })

  it('defect and scrap bins count as a defect transfer, others do not', () => {
    expect(isDefectOrScrapKind(3)).toBe(true)
    expect(isDefectOrScrapKind(5)).toBe(true)
    expect(isDefectOrScrapKind(1)).toBe(false)
    expect(isDefectOrScrapKind(null)).toBe(false)
  })
})

describe('sourceStockWarehouseId', () => {
  const list = [site(10, 'Dego Cần Thơ', 1), bin(11, 10, 1), bin(12, 10, 2), bin(13, 10, 5), site(30, 'Kho cũ', 1), bin(31, 30, 1), bin(32, 30, 1)]

  it('asks the one bin of the kind being taken, not the whole site', () => {
    expect(sourceStockWarehouseId(10, 10, 1, list)).toBe(11)
    expect(sourceStockWarehouseId(10, 10, 2, list)).toBe(12)
  })
  it('follows the picked kind when the saved doc sits in another bin', () => {
    expect(sourceStockWarehouseId(11, 10, 2, list)).toBe(12)
    expect(sourceStockWarehouseId(11, 10, 1, list)).toBe(11)
  })
  it('asks the whole site when it has several bins of the kind, but keeps the bin the doc is in', () => {
    expect(sourceStockWarehouseId(30, 30, 1, list)).toBe(30)
    expect(sourceStockWarehouseId(31, 30, 1, list)).toBe(31)
  })
  it('keeps the warehouse of the doc for receipts, sites without that bin and empty docs', () => {
    expect(sourceStockWarehouseId(10, 10, null, list)).toBe(10)
    expect(sourceStockWarehouseId(10, 10, 3, list)).toBe(10)
    expect(sourceStockWarehouseId(null, null, 1, list)).toBeNull()
  })
})
