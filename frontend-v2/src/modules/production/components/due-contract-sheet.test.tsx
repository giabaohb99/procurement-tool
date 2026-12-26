import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { DueItem } from '../types/processor'
import { DueContractSheet } from './due-contract-sheet'

const state = vi.hoisted(() => ({ perms: new Set<string>(), result: {} as Record<string, unknown> }))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-contracts', () => ({ useContract: () => state.result }))
vi.mock('../hooks/use-processor-docs', () => ({ useContractFlags: () => ({ mutate: vi.fn(), isPending: false }) }))
vi.mock('./contract-files-card', () => ({ ContractFilesCard: () => null }))

const row = { kind: 'contract', id: 41, supplier_id: 3, supplier_code: 'NGC', supplier_name: 'Nơi B', doc_label: 'HD-41', company_name: 'Công ty A' } as DueItem
const contract = {
  id: 41, code: 'HD-41', title: 'Gia công chai', contract_type: 'purchase', start_date: '2026-01-01', end_date: '2026-12-01',
  signed: true, status: 'active', is_processing: true, is_renewing: false, can_edit: true, days_left: -25, processor_expiry: 5, note: '',
}
const renderSheet = () =>
  render(<MemoryRouter><DueContractSheet row={row} backTo="/production/processor-documents?page=2" onClose={vi.fn()} /></MemoryRouter>)

describe('DueContractSheet', () => {
  beforeEach(() => {
    state.perms = new Set(['contract.read'])
    state.result = { data: contract, isLoading: false, isError: false }
  })

  it('shows the contract and a way to its full page, without actions for a reader', () => {
    renderSheet()
    expect(screen.getByText('HD-41')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Mở trang hợp đồng' })).toHaveAttribute('href', '/production/contracts/41')
    expect(screen.queryByRole('link', { name: 'Nơi B' })).toBeNull()
    expect(screen.queryByRole('button', { name: /gia hạn/i })).toBeNull()
  })

  it('offers both renew and mark-renewing to a contract editor, since the sheet has no form', () => {
    state.perms = new Set(['contract.read', 'contract.write', 'supplier_license.write', 'supplier.read'])
    renderSheet()
    expect(screen.getByRole('button', { name: 'Gia hạn hợp đồng' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Đánh dấu đang gia hạn' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /hợp đồng gia công/ })).toBeNull()
    expect(screen.getByRole('link', { name: 'Nơi B' })).toBeInTheDocument()
  })

  it('says so when the contract cannot be loaded, and still lets the reader open the page', () => {
    state.result = { data: undefined, isLoading: false, isError: true }
    renderSheet()
    expect(screen.getByRole('status')).toHaveTextContent('Không tải được hợp đồng')
    expect(screen.getByRole('link', { name: 'Mở trang hợp đồng' })).toBeInTheDocument()
  })
})
