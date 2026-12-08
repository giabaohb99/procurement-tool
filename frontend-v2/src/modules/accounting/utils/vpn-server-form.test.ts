import { describe, expect, it } from 'vitest'

import { VPN_ORG_KIND_CODE } from '@/shared/constants/statuses'
import type { VpnServer } from '../types/vpn'
import {
  VPN_DEFAULT_PORT,
  emptyVpnServerForm,
  splitVpnServerScopes,
  toVpnServerCreateBody,
  toVpnServerUpdateBody,
  validateVpnDomainLabel,
  validateVpnServerForm,
  vpnServerToForm,
} from './vpn-server-form'

const C = VPN_ORG_KIND_CODE.COMPANY
const D = VPN_ORG_KIND_CODE.DEPARTMENT
const scope = (id: number, kind: number) => ({ id, kind, kind_label: '', name: `o${id}`, code: '' })

const server = (over: Partial<VpnServer> = {}): VpnServer => ({
  id: 1,
  remote_id: 10,
  name: 'MISA',
  host: '10.0.0.5',
  port: 1433,
  status: 1,
  status_label: '',
  description: 'Kế toán',
  has_peer: true,
  netbird_peer_id: 'peer-1',
  domains: [],
  scopes: [scope(3, C), scope(7, D), scope(4, C)],
  allowed_count: 0,
  active_session_count: 0,
  sync_state: 1,
  synced_at: '',
  ...over,
})

const valid = () => ({ ...emptyVpnServerForm(), name: 'MISA', host: '10.0.0.5', companyIds: [3] })

describe('splitVpnServerScopes', () => {
  it('splits scopes by kind for the edit form', () => {
    expect(splitVpnServerScopes(server().scopes)).toEqual({ companyIds: [3, 4], departmentIds: [7] })
  })

  it('drops duplicates, unknown kinds and missing ids instead of sending them back to webvpn', () => {
    const scopes = [scope(3, C), scope(3, C), scope(5, 9), scope(0, D), scope(7, D)]
    expect(splitVpnServerScopes(scopes)).toEqual({ companyIds: [3], departmentIds: [7] })
    expect(splitVpnServerScopes(null)).toEqual({ companyIds: [], departmentIds: [] })
  })
})

describe('validateVpnServerForm', () => {
  it('requires a name, an address and at least one company, but not a department', () => {
    expect(validateVpnServerForm(valid())).toBe('')
    expect(validateVpnServerForm({ ...valid(), name: '   ' })).toBe('Nhập tên máy chủ.')
    expect(validateVpnServerForm({ ...valid(), host: '' })).toBe('Nhập địa chỉ (IP hoặc tên máy).')
    expect(validateVpnServerForm({ ...valid(), companyIds: [] })).toBe('Chọn ít nhất một công ty.')
  })

  it('rejects ports outside 1..65535 and anything that is not a whole number', () => {
    for (const port of ['0', '65536', '-1', '14.33', '1e3', 'abc', '99999999999999999999']) {
      expect(validateVpnServerForm({ ...valid(), port })).toBe('Cổng phải là số nguyên từ 1 đến 65535.')
    }
    for (const port of ['', '1', '65535', ' 1433 ']) expect(validateVpnServerForm({ ...valid(), port })).toBe('')
  })

  it('stops texts the backend would 422 on', () => {
    expect(validateVpnServerForm({ ...valid(), name: 'x'.repeat(256) })).toContain('255')
    expect(validateVpnServerForm({ ...valid(), description: 'x'.repeat(256) })).toContain('255')
  })
})

describe('toVpnServerCreateBody', () => {
  it('trims texts, defaults the port to 1433 and sends an empty port as null', () => {
    expect(emptyVpnServerForm().port).toBe(VPN_DEFAULT_PORT)
    const body = toVpnServerCreateBody({ ...valid(), name: '  MISA  ', port: ' 1433 ' })
    expect(body).toEqual({ name: 'MISA', host: '10.0.0.5', port: 1433, description: '', company_ids: [3], department_ids: [] })
    expect(toVpnServerCreateBody({ ...valid(), port: '' }).port).toBeNull()
  })
})

describe('toVpnServerUpdateBody', () => {
  it('sends nothing when the form is unchanged', () => {
    const before = vpnServerToForm(server())
    expect(toVpnServerUpdateBody({ ...before, companyIds: [4, 3] }, before)).toEqual({})
  })

  it('sends only the changed fields', () => {
    const before = vpnServerToForm(server())
    expect(toVpnServerUpdateBody({ ...before, host: '10.0.0.6', port: '' }, before)).toEqual({ host: '10.0.0.6', port: null })
  })

  it('sends BOTH scope lists when either changes, because webvpn replaces scopes wholesale', () => {
    const before = vpnServerToForm(server())
    expect(toVpnServerUpdateBody({ ...before, departmentIds: [] }, before)).toEqual({ company_ids: [3, 4], department_ids: [] })
  })

  it('prefills an empty port for a server that has none', () => {
    expect(vpnServerToForm(server({ port: null, description: '' })).port).toBe('')
  })
})

describe('validateVpnDomainLabel', () => {
  it('accepts a bare DNS label, in any case and with stray spaces', () => {
    for (const label of ['misa', 'MISA', ' misa-2 ', 'a', '9', 'x'.repeat(63)]) expect(validateVpnDomainLabel(label)).toBe('')
  })

  it('refuses a full domain name, since webvpn appends the zone itself', () => {
    expect(validateVpnDomainLabel('misa.dego.local')).toBe('Chỉ nhập nhãn (vd misa), không nhập tên miền đầy đủ.')
  })

  it('refuses empty, too long and non-DNS labels', () => {
    expect(validateVpnDomainLabel('   ')).toBe('Nhập nhãn tên miền.')
    expect(validateVpnDomainLabel('x'.repeat(64))).toBe('Nhãn tối đa 63 ký tự.')
    for (const label of ['-misa', 'misa-', 'mi sa', 'kế-toán', 'misa_1', 'misa/1']) {
      expect(validateVpnDomainLabel(label)).toContain('gạch ngang')
    }
  })
})
