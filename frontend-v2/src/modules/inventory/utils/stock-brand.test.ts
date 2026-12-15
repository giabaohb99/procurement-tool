import { describe, expect, it } from 'vitest'

import { findDefaultBrandId, formatBrandName, NO_BRAND_LABEL } from './stock-brand'

describe('formatBrandName', () => {
  it('keeps the server label and writes Chưa có thương hiệu only when it is empty', () => {
    expect(formatBrandName('DEGO')).toBe('DEGO')
    expect(formatBrandName('')).toBe(NO_BRAND_LABEL)
    expect(formatBrandName(null)).toBe('Chưa có thương hiệu')
  })
})

describe('findDefaultBrandId', () => {
  it('finds DEGO by code, case-insensitive, lowest id like the server', () => {
    expect(findDefaultBrandId([{ id: 9, code: 'ABA' }, { id: 7, code: 'dego ' }, { id: 3, code: 'DEGO' }])).toBe(3)
  })

  it('returns null when the catalog has no DEGO or is empty', () => {
    expect(findDefaultBrandId([{ id: 9, code: 'ABA' }])).toBeNull()
    expect(findDefaultBrandId([])).toBeNull()
  })
})
