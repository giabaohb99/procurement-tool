import { describe, expect, it } from 'vitest'

import type { VpnPerson } from '../types/vpn'
import { getVpnSessionLabel } from './vpn-session-label'

const person: VpnPerson = {
  remote_user_id: 1,
  employee_id: 2,
  employee_code: 'NSU1',
  full_name: 'Nguyễn An',
  email: '',
  company_name: '',
  department_name: '',
  matched: true,
  remote_status: 1,
  remote_status_label: '',
}

describe('getVpnSessionLabel', () => {
  it('names the person and the server in the kill confirmation', () => {
    expect(getVpnSessionLabel(person, 'MISA')).toBe('Nguyễn An — MISA')
    expect(getVpnSessionLabel({ ...person, full_name: '' }, 'MISA')).toBe('NSU1 — MISA')
  })

  it('falls back to the server alone when the person is unknown', () => {
    expect(getVpnSessionLabel(null, 'MISA')).toBe('MISA')
    expect(getVpnSessionLabel({ ...person, full_name: '', employee_code: '' }, 'MISA')).toBe('MISA')
  })
})
