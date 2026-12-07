import { describe, expect, it } from 'vitest'

import { formatDuration, getInitials } from './vpn-format'

describe('getInitials', () => {
  it('takes the first letter of the family name and of the given name', () => {
    expect(getInitials('Nguyễn Văn Ba')).toBe('NB')
    expect(getInitials('  Đỗ   Mộng Yến ')).toBe('ĐY')
  })

  it('handles a single word and an empty name without crashing', () => {
    expect(getInitials('admin')).toBe('A')
    expect(getInitials('')).toBe('?')
  })
})

describe('formatDuration', () => {
  it('shows minutes under an hour and hours plus minutes above', () => {
    expect(formatDuration(3335)).toBe('55 phút')
    expect(formatDuration(4000)).toBe('1 giờ 6 phút')
    expect(formatDuration(0)).toBe('0 phút')
  })

  it('leaves the cell blank for a missing or broken duration', () => {
    expect(formatDuration(null)).toBe('')
    expect(formatDuration(undefined)).toBe('')
    expect(formatDuration(-5)).toBe('')
  })
})
