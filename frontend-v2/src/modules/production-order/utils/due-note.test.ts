import { describe, expect, it } from 'vitest'

import { dueNote } from './due-note'

describe('dueNote: dự kiến có hàng so với ngày yêu cầu', () => {
  it('muộn, sớm, đúng hẹn', () => {
    expect(dueNote('2027-01-25', '2027-01-20')).toEqual({ days: 5, late: true, text: 'Muộn 5 ngày' })
    expect(dueNote('2027-01-18', '2027-01-20')).toEqual({ days: -2, late: false, text: 'Sớm 2 ngày' })
    expect(dueNote('2027-01-20', '2027-01-20')).toEqual({ days: 0, late: false, text: 'Đúng hẹn' })
  })

  it('qua tháng, qua năm; có kèm giờ thì chỉ xét ngày', () => {
    expect(dueNote('2027-01-02', '2026-12-30')?.text).toBe('Muộn 3 ngày')
    expect(dueNote('2027-01-20T23:59:00', '2027-01-20T00:01:00')?.text).toBe('Đúng hẹn')
  })

  it('thiếu một ngày hoặc ngày hỏng thì không so', () => {
    expect(dueNote(null, '2027-01-20')).toBeNull()
    expect(dueNote('2027-01-20', '')).toBeNull()
    expect(dueNote('abc', '2027-01-20')).toBeNull()
  })
})
