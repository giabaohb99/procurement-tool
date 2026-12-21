import { describe, expect, it } from 'vitest'

import { daysLeftLabel, daysUntil, describeExpiry, expiryText } from './lot-expiry'

const TODAY = '2026-12-21'

describe('hạn dùng của lô (thiết kế 08 mục 3.3)', () => {
  it('đếm ngày theo lịch, không lệch múi giờ', () => {
    expect(daysUntil('2027-01-10', TODAY)).toBe(20)
    expect(daysUntil('2026-12-21', TODAY)).toBe(0)
    expect(daysUntil('2026-12-11', TODAY)).toBe(-10)
    expect(daysUntil(null, TODAY)).toBeNull()
    expect(daysUntil('', TODAY)).toBeNull()
    expect(daysUntil('sai', TODAY)).toBeNull()
  })

  it('bảng chỉ ghi số ngày khi sắp hết hạn hoặc đã hết hạn', () => {
    expect(expiryText(describeExpiry('2027-01-10', TODAY))).toBe('10/01/2027 (còn 20 ngày)')
    expect(expiryText(describeExpiry('2027-06-15', TODAY))).toBe('15/06/2027')
    expect(expiryText(describeExpiry('2026-05-03', TODAY))).toBe('03/05/2026 (đã hết hạn)')
    expect(expiryText(describeExpiry(null, TODAY))).toBe('')
  })

  it('hạn bằng hôm nay vẫn còn hạn, như máy chọn lô', () => {
    const view = describeExpiry(TODAY, TODAY)
    expect(view.tone).toBe('soon')
    expect(daysLeftLabel(view)).toBe('hết hạn hôm nay')
  })

  it('hộp chọn lô luôn ghi số ngày', () => {
    expect(expiryText(describeExpiry('2027-06-15', TODAY), true)).toBe('15/06/2027 (còn 176 ngày)')
    expect(describeExpiry('2026-05-03', TODAY).tone).toBe('expired')
  })
})
