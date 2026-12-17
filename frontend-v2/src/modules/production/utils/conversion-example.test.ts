import { describe, expect, it } from 'vitest'

import { conversionExample } from './conversion-example'

describe('conversionExample', () => {
  it('multiplies the sample quantity by the factor', () => {
    expect(conversionExample('Bao', 25, 'Cái')).toBe('Mua 10 Bao → nhập kho 250 Cái')
  })

  it('keeps tiny and large factors exact (no float tail)', () => {
    expect(conversionExample('Bao', 0.002, 'kg')).toBe('Mua 10 Bao → nhập kho 0,02 kg')
    expect(conversionExample('Tấn', '1000000', 'g')).toBe('Mua 10 Tấn → nhập kho 10.000.000 g')
    expect(conversionExample('Bao', '0.000001', 'g')).toBe('Mua 10 Bao → nhập kho 0,00001 g')
  })

  it('returns null when data is missing, zero or negative', () => {
    expect(conversionExample('', 25, 'Cái')).toBeNull()
    expect(conversionExample('Bao', 25, '  ')).toBeNull()
    expect(conversionExample('Bao', null, 'Cái')).toBeNull()
    expect(conversionExample('Bao', 0, 'Cái')).toBeNull()
    expect(conversionExample('Bao', -3, 'Cái')).toBeNull()
    expect(conversionExample('Bao', 'abc', 'Cái')).toBeNull()
  })
})
