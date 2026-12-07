import { describe, expect, it } from 'vitest'

import type { VpnActivityEvent, VpnPersonAppSession, VpnPersonSession } from '../types/vpn'
import { buildVpnActivity, toVpnActivityItems } from './vpn-activity'

const session = (over: Partial<VpnPersonSession>): VpnPersonSession => ({
  id: 1,
  server_name: 'MISA 1433',
  status: 2,
  status_label: '',
  connected_at: '2026-12-05T01:00:00Z',
  disconnected_at: '',
  last_heartbeat_at: '',
  duration_seconds: 600,
  client_ip: '1.1.1.1',
  client_virtual_ip: '',
  device_name: 'may-a',
  ...over,
})

const app = (over: Partial<VpnPersonAppSession>): VpnPersonAppSession => ({
  id: 9,
  device_name: 'may-a',
  client_ip: '2.2.2.2',
  status: 2,
  status_label: '',
  logout_reason: 1,
  logout_reason_label: '',
  logged_in_at: '2026-12-05T00:00:00Z',
  logged_out_at: '2026-12-05T02:00:00Z',
  last_heartbeat_at: '',
  ...over,
})

describe('buildVpnActivity', () => {
  it('merges connections and app logins into one list, newest first', () => {
    const items = buildVpnActivity([session({})], [app({})])
    expect(items.map((i) => i.key)).toEqual(['a-out-9', 's-1', 'a-in-9'])
  })

  it('puts the difference in the leading verb, like webvpn', () => {
    const [live] = buildVpnActivity([session({ status: 1 })], [])
    const [killed] = buildVpnActivity([session({ status: 3 })], [])
    const [ended] = buildVpnActivity([session({ status: 2 })], [])
    expect([live.verb, live.tone]).toEqual(['Đang kết nối', 'live'])
    expect([killed.verb, killed.tone]).toEqual(['Bị buộc ngắt', 'alert'])
    expect([ended.verb, ended.tone]).toEqual(['Đã ngắt kết nối', 'done'])
  })

  it('names the logout reason and flags a lost connection in red', () => {
    const lost = buildVpnActivity([], [app({ logout_reason: 3 })]).find((i) => i.kind === 'logout')
    const exit = buildVpnActivity([], [app({ logout_reason: 2 })]).find((i) => i.kind === 'logout')
    expect([lost?.verb, lost?.tone]).toEqual(['Đăng xuất do mất kết nối', 'alert'])
    expect(exit?.verb).toBe('Thoát ứng dụng')
  })

  it('shows only the login of an app that is still open', () => {
    const items = buildVpnActivity([], [app({ status: 1, logout_reason: null, logged_out_at: '' })])
    expect(items.map((i) => i.kind)).toEqual(['login'])
  })

  it('copes with missing sections and missing times', () => {
    expect(buildVpnActivity(null, undefined)).toEqual([])
    const items = buildVpnActivity([session({ id: 2, connected_at: '' }), session({ id: 3 })], [])
    expect(items.map((i) => i.key)).toEqual(['s-3', 's-2'])
  })
})

describe('toVpnActivityItems', () => {
  const event = (over: Partial<VpnActivityEvent>): VpnActivityEvent => ({
    key: 'connect-1',
    kind: 'connect',
    at: '2026-12-05T01:00:00Z',
    status: 2,
    logout_reason: 0,
    logout_reason_label: '',
    server_name: 'MISA 1433',
    duration_seconds: 3300,
    client_ip: '1.1.1.1',
    device_name: '',
    person: null,
    ...over,
  })

  it('keeps the server order instead of re-sorting (the server already paginated the merged list)', () => {
    const items = toVpnActivityItems([
      event({ key: 'old', at: '2026-12-01T00:00:00Z' }),
      event({ key: 'new', at: '2026-12-09T00:00:00Z' }),
    ])
    expect(items.map((i) => i.key)).toEqual(['old', 'new'])
  })

  it('uses the same verbs and colours as the per-person timeline', () => {
    const [ended, killed, login, lost] = toVpnActivityItems([
      event({}),
      event({ key: 'k', status: 3 }),
      event({ key: 'l', kind: 'login', server_name: '', duration_seconds: null }),
      event({ key: 'o', kind: 'logout', logout_reason: 3 }),
    ])
    expect([ended.verb, ended.tone, ended.target]).toEqual(['Đã ngắt kết nối', 'done', 'MISA 1433'])
    expect([killed.verb, killed.tone]).toEqual(['Bị buộc ngắt', 'alert'])
    expect([login.verb, login.target, login.durationSeconds]).toEqual(['Đăng nhập ứng dụng', '', null])
    expect([lost.verb, lost.tone, lost.target]).toEqual(['Đăng xuất do mất kết nối', 'alert', ''])
  })

  it('returns an empty list for missing data', () => {
    expect(toVpnActivityItems(undefined)).toEqual([])
    expect(toVpnActivityItems(null)).toEqual([])
  })
})
