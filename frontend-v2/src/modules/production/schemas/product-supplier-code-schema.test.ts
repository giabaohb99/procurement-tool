import { describe, expect, it } from 'vitest'

import { productSupplierCodeSchema } from './product-supplier-code-schema'

const base = { supplier_id: '3', stock_condition: '1', supplier_item_code: 'A', supplier_item_name: '', supplier_unit_id: null, conversion_factor: null, note: '' }
const parse = (patch: Record<string, unknown>) => productSupplierCodeSchema.safeParse({ ...base, ...patch })

describe('productSupplierCodeSchema', () => {
  it('accepts an empty factor and a plain one', () => {
    expect(parse({}).success).toBe(true)
    expect(parse({ conversion_factor: 24.5 }).success).toBe(true)
  })
  it('rejects negative, over-precise and oversized factors', () => {
    expect(parse({ conversion_factor: -1 }).success).toBe(false)
    expect(parse({ conversion_factor: 0.1234567 }).success).toBe(false)
    expect(parse({ conversion_factor: 1e12 }).success).toBe(false)
  })
  it('caps the strings like the backend (100, 255, 500)', () => {
    expect(parse({ supplier_item_code: 'x'.repeat(101) }).success).toBe(false)
    expect(parse({ supplier_item_name: 'x'.repeat(256) }).success).toBe(false)
    expect(parse({ note: 'x'.repeat(501) }).success).toBe(false)
    expect(parse({ note: 'x'.repeat(500) }).success).toBe(true)
  })
})
