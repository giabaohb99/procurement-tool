import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Contract } from '../types/contract'
import { ContractDetailRelated } from './contract-detail-related'

const state = vi.hoisted(() => ({ perms: new Set<string>(), suppliers: [] as unknown[], enabled: undefined as boolean | undefined }))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/shared/audit', () => ({ AuditTimeline: () => <div>lịch sử</div> }))
vi.mock('@/shared/audit/use-audit-logs', () => ({ useAuditLogs: () => ({ data: [] }) }))
vi.mock('../hooks/use-processor-docs', () => ({ useContractFlags: () => ({ mutate: vi.fn(), isPending: false }) }))
vi.mock('./contract-files-card', () => ({ ContractFilesCard: () => null }))
vi.mock('../hooks/use-suppliers', () => ({
  useSuppliers: (_: unknown, opts: { enabled: boolean }) => {
    state.enabled = opts.enabled
    return { data: opts.enabled ? { items: state.suppliers } : undefined }
  },
}))

const contract = (patch: Partial<Contract> = {}) =>
  ({
    id: 4, code: 'HD4', party_type: 'supplier', party_type_label: 'Nhà cung cấp', party_code: 'NCC1', party_name: 'Bao bì A',
    start_date: '2026-01-01', end_date: '2026-12-31', days_left: 9, expiry: 'expiring_soon', is_processing: true, ...patch,
  }) as Contract

const show = (c: Contract, formDirty = false) =>
  render(<MemoryRouter><ContractDetailRelated contract={c} formDirty={formDirty} /></MemoryRouter>)

describe('ContractDetailRelated', () => {
  beforeEach(() => {
    state.perms = new Set(['supplier.read', 'supplier_license.write'])
    state.suppliers = [{ id: 1, code: 'NCC10', tax_code: '999' }, { id: 7, code: 'NCC1', tax_code: '031' }]
  })

  it('links the supplier whose code matches exactly, not the first LIKE hit', () => {
    show(contract())
    expect(screen.getByRole('link', { name: /Xem hồ sơ nhà cung cấp/ })).toHaveAttribute('href', '/production/suppliers/7')
    expect(screen.getByText('031')).toBeInTheDocument()
    expect(screen.queryByText('999')).toBeNull()
  })

  it('does not look the supplier up without supplier.read or for a customer', () => {
    state.perms = new Set()
    const { unmount } = show(contract())
    expect(state.enabled).toBe(false)
    expect(screen.getByText('Bao bì A')).toBeInTheDocument()
    expect(screen.queryByRole('link')).toBeNull()
    unmount()
    state.perms = new Set(['supplier.read'])
    show(contract({ party_type: 'customer' }))
    expect(state.enabled).toBe(false)
  })

  it('locks the processing buttons while the form has unsaved edits', () => {
    show(contract(), true)
    expect(screen.getByRole('button', { name: 'Gia hạn hợp đồng' })).toBeDisabled()
  })

  it('no buttons without the permission, no history block without logs', () => {
    state.perms = new Set(['supplier.read'])
    show(contract({ end_date: '', days_left: null }))
    expect(screen.queryByRole('button')).toBeNull()
    expect(screen.getByText('Không thời hạn')).toBeInTheDocument()
    expect(screen.queryByText('lịch sử')).toBeNull()
  })
})
