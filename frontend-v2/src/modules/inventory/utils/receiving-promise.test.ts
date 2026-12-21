import { describe, expect, it } from 'vitest'

import { isPromisePreset, promiseRange } from './receiving-promise'

describe('promiseRange (U1, lọc hẹn giao)', () => {
  //  Thứ Tư 23/12/2026.
  const wednesday = new Date(2026, 11, 23)

  it('today is one day, overdue ends yesterday with no start', () => {
    expect(promiseRange('today', wednesday)).toEqual({ from: '2026-12-23', to: '2026-12-23' })
    expect(promiseRange('overdue', wednesday)).toEqual({ from: '', to: '2026-12-22' })
  })

  it('this week runs Monday to Sunday, also when today is Sunday or Monday', () => {
    expect(promiseRange('week', wednesday)).toEqual({ from: '2026-12-21', to: '2026-12-27' })
    expect(promiseRange('week', new Date(2026, 11, 27))).toEqual({ from: '2026-12-21', to: '2026-12-27' })
    expect(promiseRange('week', new Date(2026, 11, 21))).toEqual({ from: '2026-12-21', to: '2026-12-27' })
  })

  it('custom passes the picked dates through, empty when nothing picked', () => {
    expect(promiseRange('custom', wednesday, '2026-12-01', '2026-12-10')).toEqual({ from: '2026-12-01', to: '2026-12-10' })
    expect(promiseRange('custom', wednesday)).toEqual({ from: '', to: '' })
  })

  it('rejects unknown presets from a hand-edited link', () => {
    expect(isPromisePreset('week')).toBe(true)
    expect(isPromisePreset('all')).toBe(false)
    expect(isPromisePreset('')).toBe(false)
  })
})
