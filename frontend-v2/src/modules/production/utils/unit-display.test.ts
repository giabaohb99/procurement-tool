import { describe, expect, it } from 'vitest'

import type { Unit } from '../types/unit'
import { getUnitConversionText } from './unit-display'

const unit = (patch: Partial<Unit>): Unit => ({ id: 1, code: 'Kg', name: 'Kg', is_active: true, ...patch })

describe('getUnitConversionText', () => {
  it('drops the trailing zeros of the DECIMAL string the server sends', () => {
    expect(getUnitConversionText(unit({ factor_to_base: '1000.0000000000', base_unit_name: 'Gram' }))).toBe('1 Kg = 1.000 Gram')
    expect(getUnitConversionText(unit({ factor_to_base: '0.5000000000', base_unit_name: 'Gram' }))).toBe('1 Kg = 0,5 Gram')
  })
  it('names the base unit instead of printing 1 = 1', () => {
    expect(getUnitConversionText(unit({ is_base: true, factor_to_base: '1.0000000000', base_unit_name: 'Kg' }))).toBe('Đơn vị gốc')
  })
  it('stays empty without a factor or without a base unit', () => {
    expect(getUnitConversionText(unit({ factor_to_base: null, base_unit_name: '' }))).toBe('')
    expect(getUnitConversionText(unit({ factor_to_base: '0', base_unit_name: 'Gram' }))).toBe('')
    expect(getUnitConversionText(unit({ factor_to_base: '1000', base_unit_name: '' }))).toBe('')
  })
})
