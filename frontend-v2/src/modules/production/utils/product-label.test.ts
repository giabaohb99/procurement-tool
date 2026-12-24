import { describe, expect, it } from 'vitest'

import { canUseLinearBarcode, clampCopies, paginateLabels, parseLabelIds } from './product-label'

describe('product label helpers', () => {
  it('ignores junk and repeated ids in the address', () => {
    expect(parseLabelIds('5,abc,5,0,-1,,7')).toEqual([5, 7])
    expect(parseLabelIds(null)).toEqual([])
  })

  it('keeps the number of labels within limits', () => {
    expect(['', '-3', '2.9', '9999', 'x'].map(clampCopies)).toEqual([0, 0, 2, 200, 0])
  })

  it('fills one sheet before starting the next and drops codes set to zero', () => {
    const pages = paginateLabels([{ item: 'A', copies: 25 }, { item: 'B', copies: 0 }, { item: 'C', copies: 1 }], 24)
    expect(pages.map((p) => p.length)).toEqual([24, 2])
    expect(pages[1]).toEqual(['A', 'C'])
  })

  it('refuses linear barcodes for accented or very long codes', () => {
    expect(['CHT0029', 'NHÃN01', 'A'.repeat(17), ''].map(canUseLinearBarcode)).toEqual([true, false, false, false])
  })
})
