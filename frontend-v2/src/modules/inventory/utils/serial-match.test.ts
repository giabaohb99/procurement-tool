import { describe, expect, it } from 'vitest'

import { serialItemPath, serialMatchTarget } from './serial-match'

const row = { product_code: 'HH00005', brand_id: 3, matched_serial: true }

describe('serialMatchTarget', () => {
  it('opens the item with the brand of the single serial row and the scanned serial', () => {
    expect(serialMatchTarget({ items: [row], total: 1 }, ' DEMO-IT004 ')).toBe(
      '/inventory/items/HH00005?brand_id=3&serial=DEMO-IT004',
    )
  })

  it('uses brand_id=0 for no brand and leaves it out when the server omits the key', () => {
    expect(serialMatchTarget({ items: [{ ...row, brand_id: null }], total: 1 }, 'S1')).toBe(
      '/inventory/items/HH00005?brand_id=0&serial=S1',
    )
    expect(serialMatchTarget({ items: [{ product_code: 'HH00005', matched_serial: true }], total: 1 }, 'S1')).toBe(
      '/inventory/items/HH00005?serial=S1',
    )
  })

  it('encodes the product code and the serial', () => {
    expect(serialMatchTarget({ items: [{ ...row, product_code: 'A/B' }], total: 1 }, 'X Y&1')).toBe(
      '/inventory/items/A%2FB?brand_id=3&serial=X+Y%261',
    )
  })

  it('keeps the physical warehouse picked on the stock screen (N3), ignores Mọi kho', () => {
    expect(serialMatchTarget({ items: [row], total: 1 }, 'S1', '7')).toBe('/inventory/items/HH00005?site_id=7&brand_id=3&serial=S1')
    expect(serialMatchTarget({ items: [row], total: 1 }, 'S1', 'all')).toBe('/inventory/items/HH00005?brand_id=3&serial=S1')
  })

  it('returns null unless exactly one row matched by serial is left', () => {
    expect(serialMatchTarget(undefined, 'S1')).toBeNull()
    expect(serialMatchTarget({ items: [], total: 0 }, 'S1')).toBeNull()
    expect(serialMatchTarget({ items: [{ ...row, matched_serial: false }], total: 1 }, 'S1')).toBeNull()
    expect(serialMatchTarget({ items: [{ product_code: 'HH00005', brand_id: 3 }], total: 1 }, 'S1')).toBeNull()
    expect(serialMatchTarget({ items: [row, { ...row, product_code: 'NAP0070' }], total: 2 }, 'S1')).toBeNull()
    expect(serialMatchTarget({ items: [row], total: 3 }, 'S1')).toBeNull()
  })
})

describe('serialItemPath', () => {
  it('opens the item page with the serial, every brand', () => {
    expect(serialItemPath('HH/005', ' DEMO-IT001 ')).toBe('/inventory/items/HH%2F005?serial=DEMO-IT001')
  })
})
