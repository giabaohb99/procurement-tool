import { describe, expect, it } from 'vitest'

import type { StockReason } from '../types/stock-doc'
import {
  filterStockReasons,
  isFilteringStockReasons,
  REASON_FILTER_ALL,
  REASON_LOCK_EDITABLE,
  REASON_LOCK_SYSTEM,
  REASON_STATUS_ACTIVE,
  REASON_STATUS_INACTIVE,
} from './stock-reason-filter'

function reason(over: Partial<StockReason>): StockReason {
  return {
    id: 1,
    code: 'XUAT_HUY',
    name: 'Xuất hủy',
    doc_type: 2,
    doc_type_label: 'Xuất',
    report_group: 3,
    is_loss: false,
    is_zero_cost: false,
    needs_source: false,
    is_system: true,
    is_active: true,
    sort_order: 1,
    description: '',
    from_sub_kind: 5,
    to_sub_kind: null,
    ...over,
  }
}

const ROWS = [
  reason({ bins_locked: true }),
  reason({ id: 2, code: 'XUAT_KHAC', name: 'Xuất khác', bins_locked: false }),
  reason({ id: 3, code: 'NHAP_MAU', name: 'Nhập mẫu', is_active: false }),
]
const NONE = { q: '', status: REASON_FILTER_ALL, lock: REASON_FILTER_ALL }

describe('filterStockReasons', () => {
  it('keeps every row when no filter is on, and survives missing data', () => {
    expect(filterStockReasons(ROWS, NONE)).toHaveLength(3)
    expect(filterStockReasons(undefined, NONE)).toEqual([])
  })

  it('matches code or name without diacritics and ignores surrounding spaces', () => {
    expect(filterStockReasons(ROWS, { ...NONE, q: '  xuat huy ' }).map((r) => r.id)).toEqual([1])
    expect(filterStockReasons(ROWS, { ...NONE, q: 'nhap_mau' }).map((r) => r.id)).toEqual([3])
    expect(filterStockReasons(ROWS, { ...NONE, q: 'khong co' })).toEqual([])
  })

  it('splits active from inactive', () => {
    expect(filterStockReasons(ROWS, { ...NONE, status: REASON_STATUS_ACTIVE }).map((r) => r.id)).toEqual([1, 2])
    expect(filterStockReasons(ROWS, { ...NONE, status: REASON_STATUS_INACTIVE }).map((r) => r.id)).toEqual([3])
  })

  it('treats a missing bins_locked as editable, never as system', () => {
    expect(filterStockReasons(ROWS, { ...NONE, lock: REASON_LOCK_SYSTEM }).map((r) => r.id)).toEqual([1])
    expect(filterStockReasons(ROWS, { ...NONE, lock: REASON_LOCK_EDITABLE }).map((r) => r.id)).toEqual([2, 3])
  })
})

describe('isFilteringStockReasons', () => {
  it('only counts a blank keyword as no filter', () => {
    expect(isFilteringStockReasons({ ...NONE, q: '   ' }, REASON_FILTER_ALL)).toBe(false)
    expect(isFilteringStockReasons(NONE, '2')).toBe(true)
    expect(isFilteringStockReasons({ ...NONE, lock: REASON_LOCK_SYSTEM }, REASON_FILTER_ALL)).toBe(true)
  })
})
