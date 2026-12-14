import { describe, expect, it } from 'vitest'

import type { ProductSupplierCode } from '../types/product-supplier-code'
import { buildSupplierCodePatch, needsReapproval, normalizeDecimal, willRecomputeFactor, type SupplierCodeEditValues } from './supplier-code-patch'

const pair = (patch: Partial<ProductSupplierCode> = {}): ProductSupplierCode =>
  ({
    id: 1, product_id: 7, supplier_id: 3, supplier_item_code: 'A-1', supplier_item_name: 'Chai', supplier_unit_id: 5,
    conversion_factor: '24.000000', stock_condition: 1, status: 2, note: '', ...patch,
  }) as ProductSupplierCode

const same = (p: ProductSupplierCode): SupplierCodeEditValues => ({
  supplier_item_code: p.supplier_item_code, supplier_item_name: p.supplier_item_name, supplier_unit_id: p.supplier_unit_id,
  conversion_factor: Number(p.conversion_factor), note: p.note,
})

describe('buildSupplierCodePatch', () => {
  it('returns nothing when nothing changed (24.000000 equals 24)', () => {
    expect(buildSupplierCodePatch(pair(), same(pair()))).toEqual({})
  })
  it('sends only changed fields and never the forbidden ones', () => {
    const patch = buildSupplierCodePatch(pair(), { ...same(pair()), supplier_item_code: ' B-2 ', note: 'x' })
    expect(patch).toEqual({ supplier_item_code: 'B-2', note: 'x' })
    for (const key of ['product_id', 'supplier_id', 'stock_condition']) expect(patch).not.toHaveProperty(key)
  })
  it('drops an empty or zero factor instead of sending null', () => {
    expect(buildSupplierCodePatch(pair(), { ...same(pair()), conversion_factor: null })).toEqual({})
    expect(buildSupplierCodePatch(pair(), { ...same(pair()), conversion_factor: 0 })).toEqual({})
  })
  it('a unit change with an untouched factor is a recompute', () => {
    const patch = buildSupplierCodePatch(pair(), { ...same(pair()), supplier_unit_id: 9 })
    expect(patch).toEqual({ supplier_unit_id: 9 })
    expect(willRecomputeFactor(patch)).toBe(true)
    expect(willRecomputeFactor({ supplier_unit_id: 9, conversion_factor: 12 })).toBe(false)
  })
  it('can clear the unit (null) and the name (empty string)', () => {
    expect(buildSupplierCodePatch(pair(), { ...same(pair()), supplier_unit_id: null, supplier_item_name: '' })).toEqual({ supplier_unit_id: null, supplier_item_name: '' })
  })
  it('ignores the three key fields for a stopped pair', () => {
    const stopped = pair({ status: 3 })
    const patch = buildSupplierCodePatch(stopped, { supplier_item_code: 'Z', supplier_item_name: 'Tên mới', supplier_unit_id: 9, conversion_factor: 5, note: 'n' })
    expect(patch).toEqual({ supplier_item_name: 'Tên mới', note: 'n' })
  })
})

describe('needsReapproval', () => {
  it('only an approved pair touching a key field goes back to pending', () => {
    expect(needsReapproval({ status: 2 }, { supplier_item_code: 'x' })).toBe(true)
    expect(needsReapproval({ status: 2 }, { note: 'x' })).toBe(false)
    expect(needsReapproval({ status: 1 }, { supplier_item_code: 'x' })).toBe(false)
  })
})

describe('normalizeDecimal', () => {
  it('strips trailing zeros and leaves non-numbers alone', () => {
    expect(normalizeDecimal('24.000000')).toBe('24')
    expect(normalizeDecimal('0.500000')).toBe('0.5')
    expect(normalizeDecimal(null)).toBe('')
    expect(normalizeDecimal('abc')).toBe('abc')
  })
})
