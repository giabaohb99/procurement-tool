import { describe, expect, it } from 'vitest'

import { formatBomValidRange, getBomRoleStyle, isBlankDecimal } from './bom-display'

describe('isBlankDecimal', () => {
  it('treats null, empty, zero and zero strings as blank but keeps small real numbers', () => {
    expect(isBlankDecimal(null)).toBe(true)
    expect(isBlankDecimal(undefined)).toBe(true)
    expect(isBlankDecimal('')).toBe(true)
    expect(isBlankDecimal(0)).toBe(true)
    expect(isBlankDecimal('0.000000')).toBe(true)
    expect(isBlankDecimal('0.000001')).toBe(false)
    expect(isBlankDecimal('-1')).toBe(false)
    expect(isBlankDecimal(24)).toBe(false)
  })

  it('does not hide a non-numeric string (never turn data into a blank)', () => {
    expect(isBlankDecimal('abc')).toBe(false)
  })
})

describe('formatBomValidRange', () => {
  it('returns empty when no date, and an open end shows an ellipsis on the missing side', () => {
    expect(formatBomValidRange(null, null)).toBe('')
    expect(formatBomValidRange('2026-01-02', null)).toContain('…')
    expect(formatBomValidRange(null, '2026-01-02')).toMatch(/^…/)
  })
})

describe('getBomRoleStyle', () => {
  it('gives every role (including unknown codes) an icon and class', () => {
    for (const role of [0, 1, 3, 5, 8, 9, 11, 13, 99]) {
      const s = getBomRoleStyle(role)
      expect(s.icon).toBeTruthy()
      expect(s.className).not.toBe('')
    }
  })
})
