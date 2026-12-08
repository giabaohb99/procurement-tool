import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import { VpnAccessBulkBar } from './vpn-access-bulk-bar'

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true }) }))
vi.mock('../hooks/use-vpn', () => ({
  useVpnSyncMode: () => ({ data: { two_way: true } }),
  useSetVpnAccessBulk: () => ({ mutateAsync: vi.fn(), isPending: false }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: vi.fn() } }))

const misa = [{ id: 4, name: 'MISA 1433' }]

describe('VpnAccessBulkBar', () => {
  it('offers only revoke, without the server picker, on the people tab of one server', () => {
    //  Lỗi đã gặp (08/12/2026): tab Người có quyền hiện cả nút Cấp quyền cho những người vốn đã có quyền.
    render(<VpnAccessBulkBar selectedIds={[1, 2]} servers={misa} onClear={vi.fn()} revokeOnly />)
    expect(screen.getByRole('button', { name: 'Thu quyền' })).toBeEnabled()
    expect(screen.queryByRole('button', { name: 'Cấp quyền' })).not.toBeInTheDocument()
    expect(screen.queryByText('Máy chủ')).not.toBeInTheDocument()
  })

  it('keeps both actions and the server picker on the access matrix', () => {
    render(<VpnAccessBulkBar selectedIds={[1]} servers={misa} onClear={vi.fn()} />)
    expect(screen.getByRole('button', { name: 'Thu quyền' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Cấp quyền' })).toBeInTheDocument()
    expect(screen.getByText('Máy chủ')).toBeInTheDocument()
  })
})
