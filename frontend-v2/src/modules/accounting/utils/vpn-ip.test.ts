import { describe, expect, it } from 'vitest'

import { normalizeVpnIp } from './vpn-ip'

describe('normalizeVpnIp', () => {
  it('matches the same address written differently, so an already-blocked IP is not offered again', () => {
    expect(normalizeVpnIp(' 203.0.113.10 ')).toBe('203.0.113.10')
    expect(normalizeVpnIp('::FFFF:203.0.113.10')).toBe('203.0.113.10')
    expect(normalizeVpnIp('2001:DB8::1')).toBe('2001:db8::1')
  })

  it('keeps a genuine IPv6 that merely starts like a mapped address, and survives empty input', () => {
    expect(normalizeVpnIp('::ffff:abcd')).toBe('::ffff:abcd')
    expect(normalizeVpnIp('')).toBe('')
    expect(normalizeVpnIp(null)).toBe('')
    expect(normalizeVpnIp(undefined)).toBe('')
  })
})

