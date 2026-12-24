import { describe, expect, it } from 'vitest'

import type { ProductSectionSummary } from '../types/product-section-summary'
import { describeSectionSummary, getTabCount } from './section-summary-text'

const data = (patch: Partial<ProductSectionSummary> = {}): ProductSectionSummary => ({
  boms: { total: 3, active: 1 }, where_used: 4, purchases: 1200, supplier_codes: { total: 3, pending: 1 }, files: 2, ...patch,
})

describe('describeSectionSummary', () => {
  it('describes each section with its own unit', () => {
    expect(describeSectionSummary('supplier-codes', data())).toBe('3 cặp mã, 1 chờ duyệt')
    expect(describeSectionSummary('supplier-codes', data({ supplier_codes: { total: 2, pending: 0 } }))).toBe('2 cặp mã')
    expect(describeSectionSummary('files', data())).toBe('2 tệp')
    expect(describeSectionSummary('files', data({ files: 0 }))).toBe('Chưa có')
  })

  it('stays silent when the number is unknown, never pretending it is zero', () => {
    for (const key of ['supplier-codes', 'files'] as const) expect(describeSectionSummary(key, undefined)).toBeNull()
    expect(describeSectionSummary('supplier-codes', data({ supplier_codes: null }))).toBeNull()
  })
})

describe('getTabCount', () => {
  it('shows a number only when there is something to open', () => {
    expect(getTabCount('boms', data())).toBe('3')
    expect(getTabCount('where_used', data({ where_used: 1500 }))).toBe('1.500')
    expect(getTabCount('purchases', data())).toBe('1.200')
    expect(getTabCount('where_used', data({ where_used: 0 }))).toBeNull()
    expect(getTabCount('boms', data({ boms: null }))).toBeNull()
    expect(getTabCount('boms', undefined)).toBeNull()
  })
})
