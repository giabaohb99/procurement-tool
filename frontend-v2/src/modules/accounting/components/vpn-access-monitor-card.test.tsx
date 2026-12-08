import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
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
  it('lists one row per person with the servers they are on, collapsed by default', () => {
    renderCard()
    expect(screen.getByText('(2 người online · 3 máy chủ đang nối)')).toBeInTheDocument()
    //  Dòng cha chỉ đếm số máy đang nối; tên từng máy ở dòng con / ô gợi ý.
    expect(screen.getByText('3 máy chủ')).toHaveAttribute('title', 'MISA 1433, MISA 1444, MISA 1455')
    expect(screen.getByText('0 máy chủ')).toBeInTheDocument()
    //  Đóng: chưa có dòng con nên chưa có nút Ngắt từng máy.
    expect(screen.queryAllByRole('button', { name: 'Ngắt' })).toHaveLength(0)
  })

  it('opens a person to show one sub-row per server, each with its own disconnect', async () => {
    renderCard()
    await userEvent.click(screen.getByText('DegoMarketing'))
    expect(screen.getAllByRole('button', { name: 'Ngắt' })).toHaveLength(3)
    await userEvent.click(screen.getByText('DegoMarketing'))
    expect(screen.queryAllByRole('button', { name: 'Ngắt' })).toHaveLength(0)
  })

  it('opens everyone at once from the header, and quick actions do not toggle the row', async () => {
    renderCard()
    await userEvent.click(screen.getByRole('button', { name: 'Mở hết' }))
    expect(screen.getAllByRole('button', { name: 'Ngắt' })).toHaveLength(3)
    expect(screen.getByText('Mở app, chưa nối máy chủ nào')).toBeInTheDocument()
    expect(screen.getAllByRole('button', { name: /^Chặn$/ })).toHaveLength(2)
    //  Chỉ người đang nối máy chủ mới có Ngắt tất cả.
    expect(screen.getAllByRole('button', { name: 'Ngắt tất cả' })).toHaveLength(1)
  })
})
