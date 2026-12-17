import { describe, expect, it } from 'vitest'

import { daysUntil, todayInVietnam, validityDaysText, validityRange } from './legal-validity'

describe('legal-validity', () => {
  it('today follows the Vietnam calendar day, not the UTC one', () => {
    //  17:30 UTC ngày 16 là 00:30 ngày 17 ở Việt Nam.
    expect(todayInVietnam(new Date('2026-12-16T17:30:00Z'))).toBe('2026-12-17')
    expect(todayInVietnam(new Date('2026-12-16T16:30:00Z'))).toBe('2026-12-16')
  })

  it('counts whole days to the expiry date, negative once past', () => {
    expect(daysUntil('2026-12-27', '2026-12-17')).toBe(10)
    expect(daysUntil('2026-12-17', '2026-12-17')).toBe(0)
    expect(daysUntil('2025-11-05', '2026-12-17')).toBe(-407)
    expect(daysUntil(null, '2026-12-17')).toBeNull()
    expect(daysUntil('khong-phai-ngay', '2026-12-17')).toBeNull()
  })

  it('words the countdown', () => {
    expect(validityDaysText(10)).toBe('còn 10 ngày')
    expect(validityDaysText(0)).toBe('hết hạn hôm nay')
    expect(validityDaysText(-407)).toBe('quá hạn 407 ngày')
    expect(validityDaysText(null)).toBe('')
  })

  it('writes the validity range for every shape of dates', () => {
    expect(validityRange({ is_perpetual: false, valid_from: '2020-11-05', valid_to: '2025-11-05' })).toBe('05/11/2020 – 05/11/2025')
    expect(validityRange({ is_perpetual: false, valid_from: null, valid_to: '2025-11-05' })).toBe('đến 05/11/2025')
    expect(validityRange({ is_perpetual: false, valid_from: '2020-11-05', valid_to: null })).toBe('từ 05/11/2020')
    expect(validityRange({ is_perpetual: true, valid_from: '2020-11-05', valid_to: null })).toBe('Vô thời hạn')
    expect(validityRange({ is_perpetual: false, valid_from: null, valid_to: null })).toBe('Chưa có ngày')
  })
})
