import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { VpnServer } from '../types/vpn'
import { VpnServerCard } from './vpn-server-card'

function makeServer(patch: Partial<VpnServer> = {}): VpnServer {
  return {
    id: 1,
    remote_id: 10,
    name: 'MISA 1433',
    host: '10.0.0.5',
    port: 1433,
    status: 1,
    status_label: 'Đang dùng',
    description: '',
    has_peer: true,
    netbird_peer_id: 'p1',
    domains: [],
    scopes: [],
    allowed_count: 12,
    active_session_count: 0,
    sync_state: 0,
    synced_at: '',
    ...patch,
  }
}

describe('VpnServerCard', () => {
  it('shows name, status, address and how many people are allowed', () => {
    render(<VpnServerCard server={makeServer()} />)
    expect(screen.getByText('MISA 1433')).toBeInTheDocument()
    expect(screen.getByText('Đang dùng')).toBeInTheDocument()
    expect(screen.getByText('10.0.0.5:1433')).toBeInTheDocument()
    expect(screen.getByText(/Đã liên kết thiết bị/)).toBeInTheDocument()
    expect(screen.getByText('12')).toBeInTheDocument()
  })

  it('names at most three scopes and folds the rest into +N', () => {
    const scopes = ['A', 'B', 'C', 'D', 'E'].map((name, i) => ({
      kind: 1,
      kind_label: 'Công ty',
      id: i,
      name,
      code: name,
    }))
    render(<VpnServerCard server={makeServer({ scopes })} />)
    expect(screen.getByText('A, B, C +2')).toBeInTheDocument()
  })

  it('says the server has no device yet', () => {
    render(<VpnServerCard server={makeServer({ has_peer: false, scopes: [] })} />)
    expect(screen.getByText('Chưa gắn thiết bị')).toBeInTheDocument()
    expect(screen.queryByText('Đã liên kết thiết bị')).not.toBeInTheDocument()
  })

  it('has no buttons inside, because the table wraps the whole card in one', () => {
    render(<VpnServerCard server={makeServer()} />)
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
  })
})
