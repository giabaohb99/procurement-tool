import { describe, expect, it } from 'vitest'

import { formatQuantity } from '@/shared/utils/format-money'
import {
  buildSubLedgerUrl,
  describeStockStatus,
  formatCompactMoney,
  getFirstUsableSub,
  getSubAction,
  sortSubColumns,
  splitSubColumns,
} from './site-stock'
import { DEGO_CT, makeSub, MATRIX_ROWS } from './warehouse-site-fixture'

describe('sub warehouse columns', () => {
  it('keeps the user order and drops inactive sub warehouses', () => {
    const subs = [
      makeSub({ id: 3, code: 'C', name: 'C', sub_kind: 1, sort_order: 2 }),
      makeSub({ id: 1, code: 'A', name: 'A', sub_kind: 1, sort_order: 1 }),
      makeSub({ id: 2, code: 'B', name: 'B', sub_kind: 1, sort_order: 1, is_active: false }),
    ]
    expect(sortSubColumns(subs).map((sub) => sub.code)).toEqual(['A', 'C'])
  })

  it('splits by the server counted flag, not by a rule of its own', () => {
    //  Máy chủ trả `counted` sai cho một kho Dùng được: giao diện vẫn nghe máy chủ.
    const odd = makeSub({ id: 1, code: 'X', name: 'X', sub_kind: 1, counted: false })
    const { counted, notCounted } = splitSubColumns([...DEGO_CT.subs, odd])
    expect(counted.map((sub) => sub.code)).toEqual(['NLDEGO', 'VTBBDEGO', 'TPDEGO', 'DEGOCTQ', 'DEGOCTL'])
    expect(notCounted.map((sub) => sub.code)).toEqual(['X', 'DEGOCTH'])
  })

  it('picks the first usable sub warehouse for the create-doc button, or none', () => {
    expect(getFirstUsableSub(DEGO_CT.subs)?.code).toBe('NLDEGO')
    expect(getFirstUsableSub([makeSub({ id: 1, code: 'L', name: 'Lỗi', sub_kind: 3 })])).toBeUndefined()
    expect(getFirstUsableSub([])).toBeUndefined()
  })

  it('offers QC done on pending, move out on defect and scrap, nothing elsewhere', () => {
    expect(getSubAction(2)).toBe('qc-done')
    expect(getSubAction(3)).toBe('move-out')
    expect(getSubAction(5)).toBe('move-out')
    expect(getSubAction(1)).toBeNull()
    expect(getSubAction(4)).toBeNull()
    expect(getSubAction(0)).toBeNull()
  })
})

describe('stock status cell', () => {
  it('shows the server short_qty as is, never recomputing it', () => {
    //  Tính tay ra 150, máy chủ trả 180: phải bày 180.
    expect(describeStockStatus(MATRIX_ROWS[0], formatQuantity)).toEqual({ tone: 'short', text: 'Thiếu 180' })
  })

  it('says enough when a minimum is set and nothing is short, including null short_qty', () => {
    expect(describeStockStatus(MATRIX_ROWS[1], formatQuantity).text).toBe('Đủ')
    expect(describeStockStatus({ ...MATRIX_ROWS[1], short_qty: null }, formatQuantity).text).toBe('Đủ')
  })

  it('says no minimum set, or pending only when nothing is usable yet', () => {
    const base = { min_qty: null, short_qty: null }
    expect(describeStockStatus({ ...base, usable_qty: 0, on_hand_qty: 100 }, formatQuantity).tone).toBe('pending')
    expect(describeStockStatus({ ...base, usable_qty: 0, on_hand_qty: 0 }, formatQuantity).text).toBe('Chưa đặt mức')
    expect(describeStockStatus({ ...base, usable_qty: 5, on_hand_qty: 5 }, formatQuantity).text).toBe('Chưa đặt mức')
  })

  it('treats a zero minimum as a real minimum, not as unset', () => {
    expect(describeStockStatus({ min_qty: 0, short_qty: 0, usable_qty: 0, on_hand_qty: 0 }, formatQuantity).text).toBe('Đủ')
  })
})

describe('ledger link of a sub warehouse', () => {
  const specs = [
    { key: 'wh', label: 'Kho', type: 'warehouse' as const },
    { key: 'sku', label: 'Mã hàng', type: 'product' as const },
  ]

  it('uses the parameter names the report spec declares', () => {
    expect(buildSubLedgerUrl(specs, 14, 501)).toBe('/inventory/ledger?wh=14&sku=501')
    expect(buildSubLedgerUrl(specs, 14)).toBe('/inventory/ledger?wh=14')
  })

  it('falls back to the bare ledger when the spec is not loaded', () => {
    expect(buildSubLedgerUrl(undefined, 14, 501)).toBe('/inventory/ledger')
  })
})

describe('compact money', () => {
  it('writes billions and millions short, hides missing values', () => {
    expect(formatCompactMoney(1_860_000_000)).toBe('1,86 tỷ')
    expect(formatCompactMoney(25_200_000)).toBe('25,2 triệu')
    expect(formatCompactMoney(null)).toBe('')
    expect(formatCompactMoney(undefined)).toBe('')
    expect(formatCompactMoney(Number.NaN)).toBe('')
  })
})
