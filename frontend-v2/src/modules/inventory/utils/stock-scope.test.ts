import { describe, expect, it } from 'vitest'

import { scopeNotice } from './stock-scope'

describe('scopeNotice', () => {
  it('adds the hint after the server sentence', () => {
    expect(scopeNotice('Chưa được giao kho nào')).toBe('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.')
    expect(scopeNotice('Chưa được giao kho nào.')).toBe('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.')
  })

  it('returns null when the server sends nothing', () => {
    expect(scopeNotice(null)).toBeNull()
    expect(scopeNotice(undefined)).toBeNull()
    expect(scopeNotice('  ')).toBeNull()
  })
})
