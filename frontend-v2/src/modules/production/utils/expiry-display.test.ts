import { describe, expect, it } from 'vitest'

import { contractExpiryBadge, daysLeftClass, daysText } from './expiry-display'

const base = { expiry: 'valid', expiry_label: 'Còn hạn' }

describe('daysText', () => {
  it('says how many days are left, today, or how many days overdue', () => {
    expect(daysText(58)).toBe('còn 58 ngày')
    expect(daysText(0)).toBe('hết hạn hôm nay')
    expect(daysText(-13)).toBe('đã quá 13 ngày')
  })

  it('is empty when there is no end date', () => {
    expect(daysText(null)).toBe('')
    expect(daysText(undefined)).toBe('')
  })
})

describe('daysLeftClass', () => {
  it('marks overdue red and near-due amber, leaves the rest plain', () => {
    expect(daysLeftClass(-1)).toContain('text-destructive')
    expect(daysLeftClass(10, 30)).toContain('amber')
    expect(daysLeftClass(60, 30)).toBe('')
    expect(daysLeftClass(60, 90)).toContain('amber')
    expect(daysLeftClass(null)).toBe('')
  })
})

describe('contractExpiryBadge', () => {
  it('uses the processing threshold label for processing contracts, including the yellow renewing label', () => {
    expect(
      contractExpiryBadge({ ...base, is_processing: true, processor_expiry: 4, processor_expiry_label: 'Hết hạn, đang gia hạn' }),
    ).toEqual({ label: 'Hết hạn, đang gia hạn', tone: 'pending' })
    expect(
      contractExpiryBadge({ ...base, is_processing: true, processor_expiry: 2, processor_expiry_label: 'Sắp hết hạn' }),
    ).toEqual({ label: 'Sắp hết hạn', tone: 'pending' })
    expect(contractExpiryBadge({ ...base, is_processing: true, processor_expiry: 5, processor_expiry_label: 'Hết hạn' })?.tone).toBe(
      'danger',
    )
  })

  it('keeps the old 30-day label for ordinary contracts', () => {
    expect(contractExpiryBadge({ expiry: 'expiring_soon', expiry_label: 'Sắp hết hạn', is_processing: false })).toEqual({
      label: 'Sắp hết hạn',
      tone: 'pending',
    })
  })

  it('shows nothing (Không thời hạn) when there is no end date', () => {
    expect(contractExpiryBadge({ expiry: '', expiry_label: '' })).toBeNull()
    expect(
      contractExpiryBadge({ expiry: '', expiry_label: '', is_processing: true, processor_expiry: 3, processor_expiry_label: 'Thiếu ngày' }),
    ).toBeNull()
  })
})
