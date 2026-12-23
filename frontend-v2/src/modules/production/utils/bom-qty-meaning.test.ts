import { describe, expect, it } from 'vitest'

import { describeQtyUnit } from './bom-qty-meaning'

const chai = { baseQty: '1.0000', baseUnitName: 'Chai' }

describe('describeQtyUnit', () => {
  it('names the output unit, the carton or the box depending on the basis', () => {
    expect(describeQtyUnit('Cái', 1, chai)).toBe('Cái / Chai')
    expect(describeQtyUnit('Cái', 2, chai)).toBe('Cái / thùng')
    expect(describeQtyUnit('Cái', 3, chai)).toBe('Cái / hộp')
  })

  it('states the base quantity when it is not one, but not for carton lines', () => {
    const kg = { baseQty: '100.0000', baseUnitName: 'Kg' }
    expect(describeQtyUnit('Lít', 1, kg)).toBe('Lít / 100 Kg')
    expect(describeQtyUnit('Cái', 2, kg)).toBe('Cái / thùng')
  })

  it('stays readable while units or the base quantity are blank', () => {
    expect(describeQtyUnit('', 1, chai)).toBe('cho mỗi Chai')
    expect(describeQtyUnit('Cái', 1, { baseQty: null, baseUnitName: '' })).toBe('Cái / đơn vị đầu ra')
    expect(describeQtyUnit('Cái', 1, { baseQty: '0', baseUnitName: 'Chai' })).toBe('Cái / Chai')
  })
})
