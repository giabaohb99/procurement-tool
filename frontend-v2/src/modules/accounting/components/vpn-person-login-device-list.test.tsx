import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { VpnLoginDevice } from '../types/vpn'
import { VpnPersonLoginDeviceList } from './vpn-person-login-device-list'

const base: VpnLoginDevice = {
  device_name: 'degomarketing.netbird.selfhosted',
  name: 'DegoMarketing',
  os: 'Windows 11',
  version: '0.74.7',
  virtual_ip: '100.85.27.15',
  online: true,
  captured_at: '2026-12-08T03:40:07Z',
  logins: 40,
  last_seen: '2026-12-08T01:50:00Z',
  ips: ['171.233.115.186', '27.64.223.9'],
}

describe('VpnPersonLoginDeviceList', () => {
  it('shows the friendly name, online state, OS and the IPs used', () => {
    render(<VpnPersonLoginDeviceList items={[base]} />)
    expect(screen.getByText('DegoMarketing')).toHaveAttribute('title', 'degomarketing.netbird.selfhosted')
    expect(screen.getByText('Online')).toBeInTheDocument()
    expect(screen.getByText(/Windows 11 · NetBird 0\.74\.7 · IP ảo 100\.85\.27\.15/)).toBeInTheDocument()
    expect(screen.getByText(/40 lần đăng nhập · 171\.233\.115\.186, 27\.64\.223\.9/)).toBeInTheDocument()
  })

  it('does not guess Offline for a machine that is gone from NetBird', () => {
    render(<VpnPersonLoginDeviceList items={[{ ...base, online: null, os: '', version: '', virtual_ip: '' }]} />)
    expect(screen.getByText('Không còn trên NetBird')).toBeInTheDocument()
    expect(screen.queryByText('Offline')).not.toBeInTheDocument()
    expect(screen.getByText('Chưa có thông tin máy')).toBeInTheDocument()
  })

  it('says so when the person never logged in on any machine', () => {
    render(<VpnPersonLoginDeviceList items={[]} />)
    expect(screen.getByText('Chưa đăng nhập app trên máy nào.')).toBeInTheDocument()
  })
})
