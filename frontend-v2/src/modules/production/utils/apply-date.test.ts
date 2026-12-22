import { describe, expect, it } from 'vitest'

import { applyDateToIso, formatApplyDate } from './apply-date'

describe('apply date of an item group', () => {
  it('reads the stored dd/mm/yyyy text so the picker does not look empty', () => {
    expect(applyDateToIso('01/03/2026')).toBe('2026-03-01')
    expect(applyDateToIso('9/6/2026')).toBe('2026-06-09')
    expect(applyDateToIso('2026-03-01')).toBe('2026-03-01')
  })

  it('writes back dd/mm/yyyy, keeps unknown text visible, and handles blanks', () => {
    expect(formatApplyDate('2026-03-01')).toBe('01/03/2026')
    expect(formatApplyDate('đầu quý 2')).toBe('đầu quý 2')
    expect(applyDateToIso('đầu quý 2')).toBe('')
    expect(formatApplyDate(null)).toBe('')
  })
})
