import { describe, expect, it } from 'vitest'

import type { Unit } from '../types/unit'
import { buildUnitPayload, getFactorError } from './unit-conversion-form'

const saved = (patch: Partial<Unit>): Unit => ({ id: 1, code: 'X', name: 'X', is_active: true, ...patch })

describe('buildUnitPayload', () => {
  it('keeps the factor as an exact string and turns the picked category into a number', () => {
    expect(buildUnitPayload({ name: 'Oz', category: '2', factor_to_base: '28.3495231250', is_base: false })).toEqual({
      name: 'Oz', category: 2, factor_to_base: '28.349523125', is_base: false, must_be_whole: false,
    })
  })

  it('forces factor 1 on a base unit', () => {
    expect(buildUnitPayload({ category: 3, factor_to_base: null, is_base: true })).toMatchObject({ factor_to_base: '1', is_base: true })
  })

  it('clears factor and base flag when the unit moves to a group without conversion', () => {
    const body = buildUnitPayload({ category: '6', factor_to_base: '5', is_base: true }, saved({ category: 2, factor_to_base: '5' }))
    expect(body).toMatchObject({ category: 6, factor_to_base: null, is_base: false })
  })

  it('does not touch a legacy factor when the group stays without conversion', () => {
    const body = buildUnitPayload({ category: 1, factor_to_base: '5' }, saved({ category: 1, factor_to_base: '5' }))
    expect(body).not.toHaveProperty('factor_to_base')
  })
})

describe('getFactorError', () => {
  it('accepts an empty factor and rejects zero or a number over the column limit', () => {
    expect(getFactorError(null)).toBeUndefined()
    expect(getFactorError('0.0000000001')).toBeUndefined()
    expect(getFactorError('0')).toBe('Hệ số phải lớn hơn 0')
    expect(getFactorError('10000000000001')).toBe('Hệ số quá lớn')
  })
})
