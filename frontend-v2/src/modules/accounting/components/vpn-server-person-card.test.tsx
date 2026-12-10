import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import type { VpnAccessRow } from '../types/vpn'
import { VpnServerPersonCard } from './vpn-server-person-card'

//  Công tắc và nút Ngắt thật gọi API — ở đây chỉ kiểm bố cục thẻ nên chặn các hook dữ liệu của chúng.
vi.mock('../hooks/use-vpn', () => ({
  useSetVpnAccess: () => ({ mutateAsync: vi.fn(), isPending: false }),
  useVpnSyncMode: () => ({ data: { two_way: true } }),
}))
vi.mock('../hooks/use-vpn-admin', () => ({
  useKillVpnSession: () => ({ mutateAsync: vi.fn(), isPending: false }),
  useVpnActionGate: () => ({ visible: true, disabled: false, hint: undefined }),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true }),
}))

const server = { id: 9, name: 'MISA 1433' }

function makeRow(patch: Partial<VpnAccessRow> = {}): VpnAccessRow {
  return {
    remote_user_id: 7,
    employee_id: 1,
    employee_code: 'NV002',
    full_name: 'Huỳnh Gia Bảo',
    email: '',
    company_name: 'CÔNG TY TNHH DEGO HOLDING',
    department_name: 'Kế toán',
    matched: true,
    remote_status: 1,
    cells: { '9': { allowed: true, sync_state: 1, granted_at: '' } },
    session: null,
    ...patch,
  } as VpnAccessRow
}

function renderCard(row: VpnAccessRow, onToggleSelected?: () => void) {
  return render(
    <MemoryRouter>
      <VpnServerPersonCard
        row={row}
        server={server}
        selected={false}
        onToggleSelected={onToggleSelected}
      />
    </MemoryRouter>,
  )
}

describe('VpnServerPersonCard', () => {
  it('links the name to the person page and shows code, department and the short company name', () => {
    renderCard(makeRow())
    expect(screen.getByRole('link', { name: 'Huỳnh Gia Bảo' })).toHaveAttribute(
      'href',
      '/accounting/vpn-access/7',
    )
    expect(screen.getByText('NV002 · Kế toán · DEGO HOLDING')).toBeInTheDocument()
  })

  it('shows the access switch for this server, already on when the person is allowed', () => {
    renderCard(makeRow())
    expect(screen.getByRole('switch')).toBeChecked()
  })

  it('shows no session band and no disconnect button when the person is not connected', () => {
    renderCard(makeRow())
    expect(screen.queryByText('Đang kết nối')).not.toBeInTheDocument()
    expect(screen.queryAllByRole('button')).toHaveLength(0)
  })

  it('shows IP, device and a disconnect button while the person is connected', () => {
    renderCard(
      makeRow({
        session: {
          id: 3,
          connected_at: '2026-12-10T02:00:00Z',
          client_ip: '10.0.0.8',
          device_name: 'LAPTOP-KT',
        },
      }),
    )
    const band = screen.getByText('Đang kết nối').closest('div')?.parentElement as HTMLElement
    expect(within(band).getByText('10.0.0.8 · LAPTOP-KT')).toBeInTheDocument()
    expect(within(band).getByRole('button')).toBeInTheDocument()
  })

  it('toggles bulk selection from the checkbox when bulk edit is allowed', async () => {
    const onToggle = vi.fn()
    renderCard(makeRow(), onToggle)
    await userEvent.click(screen.getByRole('checkbox', { name: 'Chọn Huỳnh Gia Bảo' }))
    expect(onToggle).toHaveBeenCalledTimes(1)
  })
})
