import { describe, expect, it } from 'vitest'

import type { Unit } from '../types/unit'
import { getUnitEquivalent } from './unit-equivalent'

const unit = (id: number, name: string, factor: number | null, category = 1, is_active = true) => ({ id, name, category, factor_to_base: factor, is_active }) as unknown as Unit
const ml = unit(1, 'ML', 1)
const units = [ml, unit(2, 'Lít', 1000), unit(3, 'Tấn', 1_000_000, 2), unit(4, 'Khối', 1_000_000, 1, false)]

describe('getUnitEquivalent', () => {
  it('rewrites a big number in the larger unit of the same category', () => {
    expect(getUnitEquivalent(20_000, ml, units)).toBe('20 Lít')
    expect(getUnitEquivalent(1500, ml, units)).toBe('1,5 Lít')
  })

  it('stays silent when the result would be below one or rounded', () => {
    expect(getUnitEquivalent(500, ml, units)).toBe('')
    expect(getUnitEquivalent(1000.0005, ml, units)).toBe('')
  })

  it('ignores stopped units, empty numbers and a unit without a factor', () => {
    expect(getUnitEquivalent(5_000_000, ml, units)).toBe('5.000 Lít')
    expect(getUnitEquivalent(0, ml, units)).toBe('')
    expect(getUnitEquivalent(5000, unit(9, 'Cái', null), units)).toBe('')
    expect(getUnitEquivalent(5000, undefined, units)).toBe('')
  })
})
