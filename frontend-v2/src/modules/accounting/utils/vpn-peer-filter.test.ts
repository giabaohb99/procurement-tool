import { describe, expect, it } from 'vitest'

import type { VpnPeer } from '../types/vpn'
import {
  VPN_PEER_ANY,
  VPN_PEER_DEFAULT_FILTERS,
  type VpnPeerFilters,
  collectVpnPeerOptions,
  isVpnPeerFiltered,
  matchesVpnPeerFilters,
} from './vpn-peer-filter'

const peer = (over: Partial<VpnPeer>): VpnPeer => ({
  id: 'p1',
  name: 'DegoMarketing',
  hostname: 'desktop-abc',
  ip: '100.85.27.15',
  connected: false,
  os: 'Windows 11',
  version: '0.74.7',
  last_seen: null,
  user_name: null,
  user_email: null,
  is_server: false,
  ...over,
})

const f = (over: Partial<VpnPeerFilters>): VpnPeerFilters => ({ ...VPN_PEER_DEFAULT_FILTERS, kind: 'all', ...over })

describe('matchesVpnPeerFilters', () => {
  it('splits devices and servers like the webvpn kind filter; the default shows devices only', () => {
    const device = peer({})
    const server = peer({ is_server: true })
    expect([matchesVpnPeerFilters(device, VPN_PEER_DEFAULT_FILTERS), matchesVpnPeerFilters(server, VPN_PEER_DEFAULT_FILTERS)]).toEqual([true, false])
    expect([matchesVpnPeerFilters(device, f({ kind: 'server' })), matchesVpnPeerFilters(server, f({ kind: 'server' }))]).toEqual([false, true])
    expect([matchesVpnPeerFilters(device, f({})), matchesVpnPeerFilters(server, f({}))]).toEqual([true, true])
  })

  it('treats a null connected flag as offline, not as unknown-and-shown-everywhere', () => {
    const unknown = peer({ connected: null })
    expect(matchesVpnPeerFilters(unknown, f({ status: 'offline' }))).toBe(true)
    expect(matchesVpnPeerFilters(unknown, f({ status: 'online' }))).toBe(false)
    expect(matchesVpnPeerFilters(peer({ connected: true }), f({ status: 'online' }))).toBe(true)
  })

  it('matches OS and version exactly, so 0.74.7 does not also catch 0.74.70', () => {
    expect(matchesVpnPeerFilters(peer({ version: '0.74.70' }), f({ version: '0.74.7' }))).toBe(false)
    expect(matchesVpnPeerFilters(peer({}), f({ version: '0.74.7', os: 'Windows 11' }))).toBe(true)
    expect(matchesVpnPeerFilters(peer({ os: null }), f({ os: 'Windows 11' }))).toBe(false)
    expect(matchesVpnPeerFilters(peer({ os: null }), f({ os: VPN_PEER_ANY }))).toBe(true)
  })

  it('searches name, hostname and IP case-insensitively, ignoring surrounding spaces', () => {
    expect(matchesVpnPeerFilters(peer({}), f({ search: '  dEgOmArK ' }))).toBe(true)
    expect(matchesVpnPeerFilters(peer({}), f({ search: 'DESKTOP-ABC' }))).toBe(true)
    expect(matchesVpnPeerFilters(peer({}), f({ search: '100.85.27' }))).toBe(true)
    expect(matchesVpnPeerFilters(peer({}), f({ search: 'Windows' }))).toBe(false)
  })

  it('does not crash on a peer NetBird returned with every text field null', () => {
    const bare = peer({ name: null, hostname: null, ip: null, os: null, version: null })
    expect(matchesVpnPeerFilters(bare, f({}))).toBe(true)
    expect(matchesVpnPeerFilters(bare, f({ search: 'x' }))).toBe(false)
  })
})

describe('isVpnPeerFiltered', () => {
  it('is false on the default and when the search box only holds spaces', () => {
    expect(isVpnPeerFiltered(VPN_PEER_DEFAULT_FILTERS)).toBe(false)
    expect(isVpnPeerFiltered({ ...VPN_PEER_DEFAULT_FILTERS, search: '   ' })).toBe(false)
    expect(isVpnPeerFiltered({ ...VPN_PEER_DEFAULT_FILTERS, kind: 'all' })).toBe(true)
    expect(isVpnPeerFiltered({ ...VPN_PEER_DEFAULT_FILTERS, status: 'online' })).toBe(true)
  })
})

describe('collectVpnPeerOptions', () => {
  it('drops blanks, dedupes and sorts versions numerically', () => {
    const peers = [peer({ version: '0.74.10' }), peer({ version: '0.74.7' }), peer({ version: null }), peer({ version: ' 0.74.7 ' })]
    expect(collectVpnPeerOptions(peers, 'version')).toEqual(['0.74.7', '0.74.10'])
    expect(collectVpnPeerOptions(undefined, 'os')).toEqual([])
  })
})
