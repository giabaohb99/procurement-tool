import { describe, expect, it } from 'vitest'

import { buildScopeNotice } from './stock-scope'

describe('buildScopeNotice', () => {
  it('adds the hint after the server sentence', () => {
    expect(buildScopeNotice('Chưa được giao kho nào')).toBe('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.')
    expect(buildScopeNotice('Chưa được giao kho nào.')).toBe('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.')
  })

  it('returns null when the server sends nothing', () => {
    expect(buildScopeNotice(null)).toBeNull()
    expect(buildScopeNotice(undefined)).toBeNull()
    expect(buildScopeNotice('  ')).toBeNull()
  })
})
