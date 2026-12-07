import { describe, expect, it } from 'vitest'

import type { VpnPeer } from '../types/vpn'
import {
  type VpnServerInfoValues,
  getVpnDnsZone,
  getVpnPeerLabel,
  toVpnServerInfoBody,
  validateVpnServerInfo,
} from './vpn-server-detail'

const base: VpnServerInfoValues = { name: 'MISA 1433', peerId: 'p1', host: '100.85.220.34', port: '1433', description: '' }

describe('toVpnServerInfoBody', () => {
  it('sends nothing when nothing changed, even with stray spaces typed around values', () => {
    expect(toVpnServerInfoBody({ ...base, name: ' MISA 1433 ', host: '100.85.220.34 ' }, base)).toEqual({})
  })

  it('sends only changed fields; picking another device sends its peer id and the new host', () => {
    expect(toVpnServerInfoBody({ ...base, peerId: 'p2', host: '100.85.1.2' }, base)).toEqual({
      netbird_peer_id: 'p2',
      host: '100.85.1.2',
    })
  })

  it('clearing the device sends an empty peer id (unlink), clearing the port sends nothing for port', () => {
    expect(toVpnServerInfoBody({ ...base, peerId: '', port: '' }, base)).toEqual({ netbird_peer_id: '' })
  })

  it('sends the port as a number', () => {
    expect(toVpnServerInfoBody({ ...base, port: '1444' }, base)).toEqual({ port: 1444 })
  })
})

describe('validateVpnServerInfo', () => {
  it('rejects a port typed into the address box and out-of-range ports', () => {
    expect(validateVpnServerInfo({ ...base, host: '10.0.0.1,1444' })).toMatch(/Cổng SQL/)
    expect(validateVpnServerInfo({ ...base, host: '10.0.0.1:1444' })).toMatch(/Cổng SQL/)
    expect(validateVpnServerInfo({ ...base, port: '0' })).toMatch(/1 đến 65535/)
    expect(validateVpnServerInfo({ ...base, port: '65536' })).toMatch(/1 đến 65535/)
    expect(validateVpnServerInfo({ ...base, port: '14a' })).toMatch(/1 đến 65535/)
  })

  it('requires name and host but allows an empty port and note', () => {
    expect(validateVpnServerInfo({ ...base, name: '  ' })).toMatch(/tên máy chủ/)
    expect(validateVpnServerInfo({ ...base, host: '' })).toMatch(/địa chỉ/)
    expect(validateVpnServerInfo({ ...base, port: '', description: '' })).toBe('')
  })
})

describe('getVpnPeerLabel', () => {
  const peer = (over: Partial<VpnPeer>): VpnPeer => ({
    id: 'p1', name: 'TuriniPC', hostname: 'turini', ip: '100.85.220.34', connected: true, os: null, version: null,
    last_seen: null, user_name: null, user_email: null, is_server: true, ...over,
  })

  it('reads like webvpn: name · ip · online/offline, falling back to hostname then id', () => {
    expect(getVpnPeerLabel(peer({}))).toBe('TuriniPC · 100.85.220.34 · online')
    expect(getVpnPeerLabel(peer({ name: null, connected: false }))).toBe('turini · 100.85.220.34 · offline')
    expect(getVpnPeerLabel(peer({ name: null, hostname: null, ip: null, connected: null }))).toBe('p1 · offline')
  })
})

describe('getVpnDnsZone', () => {
  it('takes everything after the first label of any existing domain', () => {
    expect(getVpnDnsZone([{ id: 1, name: 'misa-1433.vpn.degoholding.vn', is_primary: true, is_auto: true }])).toBe(
      'vpn.degoholding.vn',
    )
  })

  it('returns empty instead of guessing when the server has no dotted domain', () => {
    expect(getVpnDnsZone([])).toBe('')
    expect(getVpnDnsZone(undefined)).toBe('')
    expect(getVpnDnsZone([{ id: 1, name: 'localonly', is_primary: true, is_auto: false }])).toBe('')
  })
})
