import { describe, expect, it } from 'vitest'

import { getTermProgress } from './contract-term'

describe('getTermProgress', () => {
  it('measures the elapsed share from the server day count', () => {
    expect(getTermProgress('2026-01-01', '2026-04-11', 25)).toBe(75)
  })

  it('clamps before the start and after the end', () => {
    expect(getTermProgress('2026-01-01', '2026-01-11', 40)).toBe(0)
    expect(getTermProgress('2026-01-01', '2026-01-11', -5)).toBe(100)
  })

  it('gives nothing when a date is missing, broken, or reversed', () => {
    expect(getTermProgress('', '2026-01-11', 5)).toBeNull()
    expect(getTermProgress('2026-01-01', '', null)).toBeNull()
    expect(getTermProgress('khong-ro', '2026-01-11', 5)).toBeNull()
    expect(getTermProgress('2026-01-11', '2026-01-11', 0)).toBeNull()
    expect(getTermProgress('2026-02-01', '2026-01-11', 5)).toBeNull()
  })
})
