import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Supplier } from '../types/supplier'
import { SupplierContractsTable } from './supplier-contracts-table'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  calls: [] as Record<string, unknown>[],
  unmarked: { items: [] as { id: number; code: string }[], total: 0 },
  mark: vi.fn(),
  confirm: vi.fn(async () => true),
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/modules/hr/hooks/use-companies', () => ({ useCompanies: () => ({ data: undefined }) }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: state.confirm }))
vi.mock('../hooks/use-contracts', () => ({
  useContracts: (params: Record<string, unknown>) => {
    state.calls.push(params)
    if (params.is_processing === 'false') return { data: state.unmarked }
    return { data: { items: [], total: 0 }, isLoading: false, isError: false, refetch: vi.fn() }
  },
}))
vi.mock('../hooks/use-processor-docs', () => ({
  useMarkSupplierContracts: () => ({ mutate: state.mark, isPending: false }),
}))

const supplier = (patch: Partial<Supplier> = {}) =>
  ({ id: 3, code: 'NCC001', name: 'Xưởng A', is_processor: true, ...patch }) as Supplier

function LocationProbe() {
  const { pathname, search } = useLocation()
  return <output data-testid="location">{pathname + search}</output>
}

function renderTable(s: Supplier) {
  const client = new QueryClient()
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <SupplierContractsTable supplier={s} />
        <LocationProbe />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

//  duoc-CR-884: thêm hợp đồng ngay ở tab của nhà cung cấp.
describe('nút Thêm hợp đồng', () => {
  it('opens the create page with the supplier filled in, and only for people who can create contracts', () => {
    state.unmarked = { items: [], total: 0 }
    state.perms = new Set(['contract.read'])
    renderTable(supplier())
    expect(screen.queryByRole('button', { name: 'Thêm hợp đồng' })).not.toBeInTheDocument()
    cleanup()
    state.perms = new Set(['contract.read', 'contract.create'])
    renderTable(supplier({ name: 'Xưởng A & B' }))
    fireEvent.click(screen.getByRole('button', { name: 'Thêm hợp đồng' }))
    const url = new URL(screen.getByTestId('location').textContent ?? '', 'http://x')
    expect(url.pathname).toBe('/production/contracts/new')
    expect(Object.fromEntries(url.searchParams)).toEqual({ supplier_id: '3', party_code: 'NCC001', party_name: 'Xưởng A & B' })
  })
})

//  bao-CR-818 (rà cụm 2, N5 + N8): dòng nhắc *Đánh dấu cả N* ở tab Hợp đồng của nơi gia công.
describe('UnmarkedProcessingReminder', () => {
  beforeEach(() => {
    state.perms = new Set(['contract.read', 'supplier_license.write'])
    state.calls = []
    state.unmarked = {
      items: [
        { id: 1, code: 'HD-01' },
        { id: 2, code: 'HD-02' },
      ],
      total: 2,
    }
    state.mark.mockClear()
    state.confirm.mockClear()
  })

  it('đếm theo đúng điều kiện của đường đánh dấu: bên ký nhà cung cấp, mã khớp nguyên văn', () => {
    renderTable(supplier())
    const count = state.calls.find((p) => p.is_processing === 'false')
    expect(count).toMatchObject({ party_type: 'supplier', party_code__eq: 'NCC001' })
    expect(count).not.toHaveProperty('party_code')
  })

  it('hiện số chưa đánh dấu; hỏi lại kèm danh sách mã rồi mới gọi đánh dấu', async () => {
    renderTable(supplier())
    expect(screen.getByText('Có 2 hợp đồng của nơi này chưa đánh dấu hợp đồng gia công.')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Đánh dấu cả 2' }))
    await waitFor(() => expect(state.mark).toHaveBeenCalledTimes(1))
    expect(state.confirm).toHaveBeenCalledWith(expect.objectContaining({ message: expect.stringContaining('HD-01, HD-02') }))
  })

  it('bấm Hủy ở hộp hỏi lại thì không đánh dấu', async () => {
    state.confirm.mockResolvedValueOnce(false)
    renderTable(supplier())
    fireEvent.click(screen.getByRole('button', { name: 'Đánh dấu cả 2' }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalled())
    expect(state.mark).not.toHaveBeenCalled()
  })

  it('thiếu supplier_license.write: chỉ có dòng nhắc, không có nút', () => {
    state.perms.delete('supplier_license.write')
    renderTable(supplier())
    expect(screen.getByText(/chưa đánh dấu hợp đồng gia công/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Đánh dấu cả/ })).toBeNull()
  })

  it('không phải nơi gia công hoặc không còn hợp đồng chưa đánh dấu: không có dòng nhắc', () => {
    renderTable(supplier({ is_processor: false }))
    expect(screen.queryByText(/chưa đánh dấu hợp đồng gia công/)).toBeNull()
    state.unmarked = { items: [], total: 0 }
    renderTable(supplier())
    expect(screen.queryByText(/chưa đánh dấu hợp đồng gia công/)).toBeNull()
  })
})
