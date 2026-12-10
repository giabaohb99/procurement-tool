import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import type { VpnAccessMatrix, VpnAccessRow } from '../types/vpn'
import { VpnAccessCard } from './vpn-access-card'

//  Công tắc thật gọi API khi gạt — ở đây chỉ kiểm bố cục thẻ nên chặn hai hook dữ liệu của nó.
vi.mock('../hooks/use-vpn', () => ({
  useSetVpnAccess: () => ({ mutateAsync: vi.fn(), isPending: false }),
  useVpnSyncMode: () => ({ data: { two_way: true } }),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true }),
}))

function makeServers(n: number): VpnAccessMatrix['servers'] {
  return Array.from({ length: n }, (_, i) => ({ id: i + 1, name: `Máy ${i + 1}`, port: null, status: 1 }))
}

function makeRow(allowedIds: number[]): VpnAccessRow {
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
    cells: Object.fromEntries(allowedIds.map((id) => [String(id), { allowed: true, sync_state: 1 }])),
  } as VpnAccessRow
}

function renderCard(servers: VpnAccessMatrix['servers'], allowed: number[] = []) {
  return render(
    <MemoryRouter>
      <VpnAccessCard row={makeRow(allowed)} servers={servers} />
    </MemoryRouter>,
  )
}

//  duoc-CR-806 — anh Được hỏi "lỡ có nhiều máy chủ thì hiển thị sao": quá 4 máy thì thu gọn sau nút "+N".
describe('VpnAccessCard', () => {
  it('shows every server switch when there are four or fewer, with no expand button', () => {
    renderCard(makeServers(2), [1])
    expect(screen.getAllByRole('switch')).toHaveLength(2)
    expect(screen.queryByRole('button', { name: /máy chủ khác/ })).not.toBeInTheDocument()
    expect(screen.getByText('1/2 máy chủ')).toBeInTheDocument()
  })

  it('collapses beyond four servers behind "+N máy chủ khác", and expands / collapses back', async () => {
    const user = userEvent.setup()
    renderCard(makeServers(6), [1, 6])
    expect(screen.getAllByRole('switch')).toHaveLength(4)
    //  Huy hiệu đếm ĐỦ mọi máy chủ, kể cả máy đang bị thu gọn (máy 6 có quyền).
    expect(screen.getByText('2/6 máy chủ')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: '+2 máy chủ khác' }))
    expect(screen.getAllByRole('switch')).toHaveLength(6)
    await user.click(screen.getByRole('button', { name: 'Thu gọn' }))
    expect(screen.getAllByRole('switch')).toHaveLength(4)
  })

  it('shortens the company name and links the person to the detail page', () => {
    renderCard(makeServers(1))
    expect(screen.getByText('NV002 · Kế toán · DEGO HOLDING')).toBeInTheDocument()
    expect(screen.getByRole('link')).toHaveAttribute('href', '/accounting/vpn-access/7')
  })
})
