import { describe, expect, it } from 'vitest'

import { buildItemGroupNames, formatUnitTotals, itemRoleLabel, STOCK_ITEM_ROLE_OPTIONS } from './item-role'

describe('STOCK_ITEM_ROLE_OPTIONS (bao-CR-810 rút gọn kho con)', () => {
  it('lists the four stocked roles first, then the unclassified one, without fees and services', () => {
    expect(STOCK_ITEM_ROLE_OPTIONS.map((option) => option.value)).toEqual(['1', '2', '3', '4', '0'])
    expect(STOCK_ITEM_ROLE_OPTIONS.map((option) => option.label)).not.toContain('Phí, dịch vụ')
  })
})

describe('itemRoleLabel', () => {
  it('prefers the server label, falls back to the generated code set', () => {
    expect(itemRoleLabel(1, 'Bao bì')).toBe('Bao bì')
    expect(itemRoleLabel(2)).toBe('Nguyên liệu')
    expect(itemRoleLabel(2, '   ')).toBe('Nguyên liệu')
  })

  it('treats a missing or unknown role as unclassified instead of a blank cell', () => {
    expect(itemRoleLabel(null)).toBe('Chưa phân loại')
    expect(itemRoleLabel(undefined)).toBe('Chưa phân loại')
    expect(itemRoleLabel(0)).toBe('Chưa phân loại')
    expect(itemRoleLabel(99)).toBe('Chưa phân loại')
  })
})

describe('buildItemGroupNames', () => {
  it('merges the catalog with the names on screen, case-insensitive, dropping blanks, sorted', () => {
    expect(buildItemGroupNames(['Nhãn', 'chai'], ['Chai', '', null, '  Thùng  '], [undefined])).toEqual(['chai', 'Nhãn', 'Thùng'])
  })

  it('returns an empty list when there is nothing', () => {
    expect(buildItemGroupNames()).toEqual([])
    expect(buildItemGroupNames([], [null])).toEqual([])
  })
})

describe('formatUnitTotals', () => {
  it('keeps different units apart instead of adding them up', () => {
    expect(formatUnitTotals([
      { unit_name: 'Cái', qty: '1200' },
      { unit_name: 'Cuộn', qty: 30 },
    ])).toBe('1.200 cái · 30 cuộn')
  })

  it('drops zero and broken quantities, writes a bare number when the unit is blank', () => {
    expect(formatUnitTotals([
      { unit_name: 'kg', qty: 0 },
      { unit_name: 'kg', qty: 'abc' },
      { unit_name: '', qty: '5' },
    ])).toBe('5')
    expect(formatUnitTotals(null)).toBe('')
    expect(formatUnitTotals([])).toBe('')
  })

  it('keeps a negative total visible, it means the ledger is wrong', () => {
    expect(formatUnitTotals([{ unit_name: 'Cái', qty: -3 }])).toBe('-3 cái')
  })
})
