import { describe, expect, it } from 'vitest'

import { buildProductStockParams, isUsableStock, sumStockQty, worstUsableExpiry, isStockTracked } from './product-stock'

const TODAY = '2026-12-22'
const usable = (patch: Record<string, unknown> = {}) => ({
  qty: '5',
  condition: 1,
  owner_type: 1,
  bucket: 'usable',
  site_kind: 'site',
  exp_date: null as string | null,
  ...patch,
})

describe('buildProductStockParams', () => {
  it('is the same shape for tab and chip so both hit one cache entry', () => {
    expect(buildProductStockParams(7)).toEqual(buildProductStockParams(7))
    expect(buildProductStockParams(7)).toMatchObject({ product_id: 7, has_stock: 1 })
  })
})

describe('isUsableStock', () => {
  it('trusts the server bucket, but never counts stock on the road or at the port', () => {
    expect(isUsableStock(usable())).toBe(true)
    expect(isUsableStock(usable({ bucket: 'held' }))).toBe(false)
    expect(isUsableStock(usable({ site_kind: 'transit' }))).toBe(false)
    expect(isUsableStock(usable({ site_kind: 'port' }))).toBe(false)
  })

  it('falls back to condition and owner when an older server sends no bucket', () => {
    expect(isUsableStock(usable({ bucket: undefined }))).toBe(true)
    expect(isUsableStock(usable({ bucket: undefined, condition: 2 }))).toBe(false)
    expect(isUsableStock(usable({ bucket: undefined, owner_type: 2 }))).toBe(false)
  })
})

describe('sumStockQty', () => {
  it('adds decimal strings and treats an empty list as zero', () => {
    expect(sumStockQty([{ qty: '1.5' }, { qty: '2' }])).toBe(3.5)
    expect(sumStockQty([])).toBe(0)
  })
})

describe('worstUsableExpiry', () => {
  it('is none for an empty list or lots without a date', () => {
    expect(worstUsableExpiry([], TODAY)).toBe('none')
    expect(worstUsableExpiry([usable()], TODAY)).toBe('none')
  })

  it('expired beats soon beats far, whatever the order', () => {
    const far = usable({ exp_date: '2028-01-01' })
    const soon = usable({ exp_date: '2027-01-10' })
    const expired = usable({ exp_date: '2026-12-01' })
    expect(worstUsableExpiry([far], TODAY)).toBe('none')
    expect(worstUsableExpiry([far, soon], TODAY)).toBe('soon')
    expect(worstUsableExpiry([soon, far, expired], TODAY)).toBe('expired')
  })

  it('a lot expiring today is still "soon", not expired (Kho rule: same day is still valid)', () => {
    expect(worstUsableExpiry([usable({ exp_date: TODAY })], TODAY)).toBe('soon')
  })

  it('ignores expired lots that are already out of the usable bucket or have zero quantity', () => {
    expect(worstUsableExpiry([usable({ exp_date: '2026-01-01', bucket: 'defect' })], TODAY)).toBe('none')
    expect(worstUsableExpiry([usable({ exp_date: '2026-01-01', qty: '0' })], TODAY)).toBe('none')
  })
})

describe('isStockTracked', () => {
  it('excludes fee / service codes and codes with stock tracking switched off, like the server ledger rule', () => {
    expect(isStockTracked({ item_role: 5, is_stock_item: true })).toBe(false)
    expect(isStockTracked({ item_role: 1, is_stock_item: false })).toBe(false)
    expect(isStockTracked({ item_role: 1, is_stock_item: true })).toBe(true)
    expect(isStockTracked({})).toBe(true)
  })
})
