import { describe, expect, it } from 'vitest'

import { getVpnServerAddress } from './vpn-server-address'

const domain = (name: string, isPrimary = false) => ({
  id: 1,
  name,
  is_primary: isPrimary,
  is_auto: false,
})

describe('getVpnServerAddress', () => {
  it('prefers the primary domain even when it is not first', () => {
    expect(
      getVpnServerAddress({
        domains: [domain('a.vpn'), domain('chinh.vpn', true)],
        host: '10.0.0.1',
        port: 1433,
      }),
    ).toBe('chinh.vpn')
  })

  it('falls back to the first domain when none is marked primary', () => {
    expect(
      getVpnServerAddress({ domains: [domain('a.vpn'), domain('b.vpn')], host: 'h', port: 1 }),
    ).toBe('a.vpn')
  })

  it('shows host:port without domains, and bare host when port is missing or 0', () => {
    expect(getVpnServerAddress({ domains: [], host: '10.0.0.1', port: 1433 })).toBe('10.0.0.1:1433')
    expect(getVpnServerAddress({ domains: [], host: '10.0.0.1', port: null })).toBe('10.0.0.1')
    expect(getVpnServerAddress({ domains: [], host: '10.0.0.1', port: 0 })).toBe('10.0.0.1')
  })
})
