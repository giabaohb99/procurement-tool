import { describe, expect, it } from 'vitest'

import { buildCreateCodeQuestion, duplicateCodeMessage, normalizeProductCode } from './product-code'

describe('product code rules (bao-CR-810)', () => {
  it('upper-cases and strips every whitespace, keeping dashes of accounting codes', () => {
    expect(normalizeProductCode(' thu kho 01 ')).toBe('THUKHO01')
    expect(normalizeProductCode('nap\t0190\n')).toBe('NAP0190')
    expect(normalizeProductCode('thu-tm-vt01')).toBe('THU-TM-VT01')
    expect(normalizeProductCode('   ')).toBe('')
    expect(normalizeProductCode(null)).toBe('')
    expect(normalizeProductCode(undefined)).toBe('')
  })

  it('says which code is taken and by what, and that a code is locked once created', () => {
    expect(duplicateCodeMessage({ product_code: 'NAP0189', product_name: 'Nắp xanh' })).toBe('Mã NAP0189 đã có: Nắp xanh')
    expect(buildCreateCodeQuestion('NAP0190')).toBe('Mã hàng không sửa được sau khi tạo. Tạo mã NAP0190?')
  })
})
