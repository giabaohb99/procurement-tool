import { describe, expect, it } from 'vitest'

import { formatBrandName, NO_BRAND_LABEL } from './stock-brand'

describe('formatBrandName', () => {
  it('keeps the server label and writes Chưa có thương hiệu only when it is empty', () => {
    expect(formatBrandName('DEGO')).toBe('DEGO')
    expect(formatBrandName('')).toBe(NO_BRAND_LABEL)
    expect(formatBrandName(null)).toBe('Chưa có thương hiệu')
  })
})
