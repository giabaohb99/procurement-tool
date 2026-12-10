import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import type { VpnPeer } from '../types/vpn'
import { VpnPeerCard } from './vpn-peer-card'

//  Nút "⋯" thật gọi API đổi tên / xóa — ở đây chỉ kiểm bố cục thẻ.
vi.mock('./vpn-peer-row-actions', () => ({
  VpnPeerRowActions: ({ locked }: { locked: boolean }) => (
    <button type="button">{locked ? 'khóa' : 'mở'}</button>
  ),
}))

function makePeer(patch: Partial<VpnPeer> = {}): VpnPeer {
  return {
    id: 'p1',
    name: 'DESKTOP-G6LILJ5',
    hostname: 'desktop-g6lilj5',
    ip: '100.85.1.2',
    connected: true,
    os: 'Windows 11',
    version: '0.36.5',
    last_seen: '2026-12-10T02:00:00Z',
    user_name: 'Âu Kim Thương',
    user_email: 'akthuong@example.com',
    is_server: false,
    ...patch,
  }
}

describe('VpnPeerCard', () => {
  it('shows name, online state, owner and the technical line', () => {
    render(<VpnPeerCard peer={makePeer()} locked={false} />)
    expect(screen.getByText('DESKTOP-G6LILJ5')).toBeInTheDocument()
    expect(screen.getByText('Online')).toBeInTheDocument()
    expect(screen.getByText('Âu Kim Thương')).toBeInTheDocument()
    expect(screen.getByText('100.85.1.2')).toBeInTheDocument()
    expect(screen.getByText(/Windows 11 · v0\.36\.5/)).toBeInTheDocument()
  })

  it('says offline and that no user owns the device, and skips a missing technical line', () => {
    render(
      <VpnPeerCard
        peer={makePeer({
          connected: null,
          user_name: null,
          user_email: null,
          ip: null,
          os: null,
          version: null,
        })}
        locked={false}
      />,
    )
    expect(screen.getByText('Offline')).toBeInTheDocument()
    expect(screen.getByText('Chưa gắn người dùng')).toBeInTheDocument()
    expect(screen.queryByText(/·/)).not.toBeInTheDocument()
  })

  it('falls back to the hostname when the device has no name, and marks servers', () => {
    render(<VpnPeerCard peer={makePeer({ name: null, is_server: true })} locked={false} />)
    expect(screen.getByText('desktop-g6lilj5')).toBeInTheDocument()
    expect(screen.getByText('Máy chủ')).toBeInTheDocument()
  })

  it('passes the snapshot lock to the row actions', () => {
    render(<VpnPeerCard peer={makePeer()} locked />)
    expect(screen.getByRole('button', { name: 'khóa' })).toBeInTheDocument()
  })
})
