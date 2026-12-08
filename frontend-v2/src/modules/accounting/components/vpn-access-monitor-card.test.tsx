import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import type { VpnOnlinePerson } from '../types/vpn'
import { VpnAccessMonitorCard } from './vpn-access-monitor-card'

vi.mock('../hooks/use-vpn-admin', () => ({
  useVpnActionGate: () => ({ visible: true, disabled: false, hint: undefined }),
  useVpnBlockedIpSet: () => new Set<string>(),
  useVpnBlockedIps: () => ({ data: [], isLoading: false, isError: false }),
  useKillVpnSession: () => ({ mutate: vi.fn(), mutateAsync: vi.fn(), isPending: false }),
  useBlockVpnIp: () => ({ mutate: vi.fn(), isPending: false }),
  useUnblockVpnIp: () => ({ mutate: vi.fn(), isPending: false }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }))

const person = {
  remote_user_id: 7,
  employee_code: 'NV048',
  full_name: 'Nguyễn Kỷ Thảo Thơ',
  email: '',
  department_name: 'Kế toán',
  company_name: '',
  matched: true,
}

const online: VpnOnlinePerson[] = [
  {
    remote_user_id: 7,
    person: person as VpnOnlinePerson['person'],
    device_name: 'degomarketing.netbird.selfhosted',
    device_label: 'DegoMarketing',
    client_ip: '171.233.115.186',
    since: '2026-12-08T01:50:00Z',
    servers: [
      { session_id: 1, server_name: 'MISA 1433', connected_at: '2026-12-08T01:51:00Z' },
      { session_id: 2, server_name: 'MISA 1444', connected_at: '2026-12-08T01:51:00Z' },
      { session_id: 3, server_name: 'MISA 1455', connected_at: '2026-12-08T01:51:00Z' },
    ],
  },
  {
    remote_user_id: 8,
    person: { ...person, remote_user_id: 8, employee_code: 'NV002', full_name: 'Huỳnh Gia Bảo' } as VpnOnlinePerson['person'],
    device_name: 'desktop-g6lilj5.netbird.selfhosted',
    device_label: 'DESKTOP-G6LILJ5',
    client_ip: '27.64.216.138',
    since: '2026-12-08T01:00:00Z',
    servers: [],
  },
]

function renderCard() {
  render(
    <MemoryRouter>
      <VpnAccessMonitorCard people={online} total={2} isLoading={false} isFetching={false} onRefresh={vi.fn()} />
    </MemoryRouter>,
  )
}

describe('VpnAccessMonitorCard', () => {
  it('shows one row per person with every server they are connected to', () => {
    renderCard()
    expect(screen.getByText('(2 người online · 3 máy chủ đang nối)')).toBeInTheDocument()
    expect(screen.getByText('MISA 1433')).toBeInTheDocument()
    expect(screen.getByText('MISA 1444')).toBeInTheDocument()
    expect(screen.getByText('MISA 1455')).toBeInTheDocument()
    expect(screen.getByText('DegoMarketing')).toBeInTheDocument()
    //  Mỗi máy chủ là một dòng con có nút Ngắt riêng.
    expect(screen.getAllByRole('button', { name: 'Ngắt' })).toHaveLength(3)
  })

  it('offers quick block and disconnect-all per person, and says when someone only opened the app', () => {
    renderCard()
    expect(screen.getAllByRole('button', { name: /^Chặn$/ })).toHaveLength(2)
    //  Chỉ người đang nối máy chủ mới có Ngắt tất cả.
    expect(screen.getAllByRole('button', { name: 'Ngắt tất cả' })).toHaveLength(1)
    expect(screen.getByText('Mở app, chưa nối máy chủ nào')).toBeInTheDocument()
  })
})
