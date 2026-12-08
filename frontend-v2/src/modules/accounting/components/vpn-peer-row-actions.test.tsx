import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import { VpnPeerRowActions } from './vpn-peer-row-actions'

vi.mock('../hooks/use-vpn-admin', () => ({
  useVpnActionGate: () => ({ visible: true, disabled: false, hint: undefined }),
  useRenameVpnPeer: () => ({ mutate: vi.fn(), isPending: false }),
  useDeleteVpnPeer: () => ({ mutate: vi.fn(), isPending: false }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn() } }))

const peer = {
  id: 'pA',
  name: 'DegoMarketing',
  hostname: null,
  ip: '100.85.27.15',
  connected: false,
  os: null,
  version: null,
  last_seen: null,
  user_name: null,
  user_email: null,
  is_server: false,
}

describe('VpnPeerRowActions', () => {
  it('locks rename / delete while the list is only a snapshot (webvpn not answering)', () => {
    render(<VpnPeerRowActions peer={peer} locked />)
    const trigger = screen.getByRole('button', { name: 'Thao tác với DegoMarketing' })
    expect(trigger).toBeDisabled()
    expect(trigger.parentElement).toHaveAttribute('title', expect.stringContaining('tạm khóa'))
  })

  it('keeps the menu usable when the list is live', () => {
    render(<VpnPeerRowActions peer={peer} />)
    expect(screen.getByRole('button', { name: 'Thao tác với DegoMarketing' })).toBeEnabled()
  })
})
