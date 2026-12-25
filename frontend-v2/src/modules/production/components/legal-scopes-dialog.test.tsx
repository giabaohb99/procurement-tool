import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { makeRecord } from '../utils/legal-test-fixtures'
import { LegalPartiesDialog } from './legal-parties-dialog'
import { LegalScopesDialog } from './legal-scopes-dialog'

const state = vi.hoisted(() => ({ perms: new Set<string>(), setScopes: vi.fn(), setParties: vi.fn(), error: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/legal-api', () => ({ legalApi: { setScopes: (...a: unknown[]) => state.setScopes(...a), setParties: (...a: unknown[]) => state.setParties(...a) } }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m), warning: vi.fn() } }))
vi.mock('../hooks/use-legal-ref-options', () => ({
  useLegalRefOptions: () => ({
    brandOptions: [{ value: '3', label: 'Thương hiệu 3' }, { value: '4', label: 'Thương hiệu 4' }],
    companyOptions: [{ value: '8', label: 'Công ty 8' }],
    canBrands: true,
    canCompanies: true,
  }),
  useLegalProcessorOptions: () => ({ options: [{ value: '11', label: 'Nơi 11' }], isError: false }),
}))
vi.mock('../hooks/use-bom-component-search', () => ({ useBomComponentSearch: () => ({ products: [], isFetching: false, isError: false }) }))

const wrap = (node: React.ReactNode) => render(<QueryClientProvider client={new QueryClient()}>{node}</QueryClientProvider>)
const scope = (over: object) => ({ id: 1, brand_id: null, company_id: null, supplier_id: null, product_id: null, relation_type: 0, relation_type_label: '', note: '', ...over })

beforeEach(() => {
  state.perms = new Set(['product.read', 'company.read', 'legal_name.write'])
  state.setScopes.mockReset()
  state.setParties.mockReset()
  state.error.mockReset()
})

describe('LegalScopesDialog', () => {
  it('saving the existing rows untouched resends them with their ids (server diff then changes nothing)', async () => {
    state.setScopes.mockResolvedValue({})
    wrap(<LegalScopesDialog record={makeRecord({ scopes: [scope({ id: 9, brand_id: 3, brand_name: 'Thương hiệu 3' })] })} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: 'Lưu phạm vi' }))
    await waitFor(() => expect(state.setScopes).toHaveBeenCalledWith(10, [{ id: 9, brand_id: 3, company_id: null, supplier_id: null, product_id: null, relation_type: 0, note: '' }]))
  })

  it('a row loaded with TWO kinds is flagged and blocked before any request', async () => {
    wrap(<LegalScopesDialog record={makeRecord({ scopes: [scope({ id: 2, brand_id: 3, product_id: 7 })] })} onClose={vi.fn()} />)
    expect(screen.getByRole('alert')).toHaveTextContent('hơn một loại')
    fireEvent.click(screen.getByRole('button', { name: 'Lưu phạm vi' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith(expect.stringMatching(/Dòng 1: chỉ được chọn MỘT/)))
    expect(state.setScopes).not.toHaveBeenCalled()
  })

  it('removing every row and saving sends an empty list, and the box says it means no restriction', async () => {
    state.setScopes.mockResolvedValue({})
    wrap(<LegalScopesDialog record={makeRecord({ scopes: [scope({ id: 2, brand_id: 3 })] })} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ dòng 1' }))
    expect(screen.getByText(/dùng được cho mọi mã mang tên này/)).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Lưu phạm vi' }))
    await waitFor(() => expect(state.setScopes).toHaveBeenCalledWith(10, []))
  })

  it('a row with a kind but no target is rejected, not dropped silently', async () => {
    wrap(<LegalScopesDialog record={makeRecord({ scopes: [] })} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: /Thêm dòng phạm vi/ }))
    expect(screen.getByRole('combobox', { name: 'Loại của dòng 1' })).toHaveFocus()
    fireEvent.click(screen.getByRole('combobox', { name: 'Loại của dòng 1' }))
    fireEvent.click(await screen.findByRole('option', { name: 'Thương hiệu' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu phạm vi' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Dòng 1: chưa chọn thương hiệu'))
    expect(state.setScopes).not.toHaveBeenCalled()
  })

  it('without product.read the brand and product kinds are not offered and an old brand row is read-only but kept', async () => {
    state.perms = new Set(['legal_name.write'])
    state.setScopes.mockResolvedValue({})
    wrap(<LegalScopesDialog record={makeRecord({ scopes: [scope({ id: 2, brand_id: 3, brand_name: 'Thương hiệu 3' })] })} onClose={vi.fn()} />)
    expect(screen.getByRole('combobox', { name: 'Loại của dòng 1' })).toBeDisabled()
    expect(screen.getByLabelText('Ghi chú dòng 1')).toBeDisabled()
    expect(screen.queryByRole('button', { name: 'Bỏ dòng 1' })).toBeNull()
    expect(screen.getByText(/Không đủ quyền đọc danh mục nguồn/)).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Lưu phạm vi' }))
    await waitFor(() => expect(state.setScopes).toHaveBeenCalledWith(10, [expect.objectContaining({ id: 2, brand_id: 3 })]))
  })

  it('server rejection (a processor flag missing) shows the sentence verbatim and keeps the box open', async () => {
    state.setScopes.mockRejectedValue({ response: { status: 400, data: { message: '"Nơi 11" chưa được đánh dấu là nơi gia công', error: { message: '"Nơi 11" chưa được đánh dấu là nơi gia công' } } } })
    const onClose = vi.fn()
    wrap(<LegalScopesDialog record={makeRecord({ scopes: [scope({ id: 2, supplier_id: 11, supplier_name: 'Nơi 11' })] })} onClose={onClose} />)
    fireEvent.click(screen.getByRole('button', { name: 'Lưu phạm vi' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('"Nơi 11" chưa được đánh dấu là nơi gia công'))
    expect(onClose).not.toHaveBeenCalled()
  })

  it('double-click saves once', async () => {
    state.setScopes.mockResolvedValue({})
    wrap(<LegalScopesDialog record={makeRecord({ scopes: [] })} onClose={vi.fn()} />)
    const button = screen.getByRole('button', { name: 'Lưu phạm vi' })
    for (let i = 0; i < 5; i++) fireEvent.click(button)
    await waitFor(() => expect(state.setScopes).toHaveBeenCalled())
    expect(state.setScopes).toHaveBeenCalledTimes(1)
  })
})

describe('LegalPartiesDialog', () => {
  it('a note-only bên is rejected with its row number, a company-only bên is accepted', async () => {
    state.setParties.mockResolvedValue({})
    wrap(<LegalPartiesDialog record={makeRecord({ parties: [] })} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: /Thêm bên/ }))
    fireEvent.change(screen.getByLabelText('Ghi chú bên 1'), { target: { value: 'chỉ ghi chú' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu các bên' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Dòng 1: chưa chọn công ty, đơn vị'))
    expect(state.setParties).not.toHaveBeenCalled()
  })

  const party = (over: object) => ({ id: 4, party_role: 1, party_role_label: '', party_name: 'Bên A', company_id: null, supplier_id: null, note: '', ...over })
  const pickFor = (name: string) => {
    fireEvent.click(screen.getByRole('combobox', { name: 'Công ty, đơn vị của bên 1' }))
    fireEvent.click(screen.getByRole('button', { name }))
  }

  it('one box answers who the party is: picking a processor replaces the company, never keeps both', async () => {
    state.setParties.mockResolvedValue({})
    wrap(<LegalPartiesDialog record={makeRecord({ parties: [party({ party_name: 'Công ty 8', company_id: 8, company_name: 'Công ty 8' })] })} onClose={vi.fn()} />)
    pickFor('Nơi 11')
    fireEvent.click(screen.getByRole('button', { name: 'Lưu các bên' }))
    await waitFor(() => expect(state.setParties).toHaveBeenCalledWith(10, [{ id: 4, party_role: 1, party_name: 'Nơi 11', company_id: null, supplier_id: 11, note: '' }]))
  })

  it('a name that is not in the list can be typed and is saved as plain text', async () => {
    state.setParties.mockResolvedValue({})
    wrap(<LegalPartiesDialog record={makeRecord({ parties: [party({ company_id: 8 })] })} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('combobox', { name: 'Công ty, đơn vị của bên 1' }))
    fireEvent.change(screen.getByPlaceholderText('Gõ tên hoặc mã để tìm…'), { target: { value: 'Nông Phát: chi nhánh 2' } })
    fireEvent.click(screen.getByRole('button', { name: /Ghi tên "Nông Phát: chi nhánh 2"/ }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu các bên' }))
    await waitFor(() => expect(state.setParties).toHaveBeenCalledWith(10, [{ id: 4, party_role: 1, party_name: 'Nông Phát: chi nhánh 2', company_id: null, supplier_id: null, note: '' }]))
  })

  it('an old typed name stays visible and is resent unchanged', async () => {
    state.setParties.mockResolvedValue({})
    wrap(<LegalPartiesDialog record={makeRecord({ parties: [party({})] })} onClose={vi.fn()} />)
    expect(screen.getByRole('combobox', { name: 'Công ty, đơn vị của bên 1' })).toHaveTextContent('Bên A')
    fireEvent.click(screen.getByRole('button', { name: 'Lưu các bên' }))
    await waitFor(() => expect(state.setParties).toHaveBeenCalledWith(10, [{ id: 4, party_role: 1, party_name: 'Bên A', company_id: null, supplier_id: null, note: '' }]))
  })

  it('removing the only row and saving sends an empty list (server deletes the missing ones)', async () => {
    state.setParties.mockResolvedValue({})
    wrap(<LegalPartiesDialog record={makeRecord({ parties: [{ id: 4, party_role: 1, party_role_label: '', party_name: 'Bên A', company_id: null, supplier_id: null, note: '' }] })} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ bên 1' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu các bên' }))
    await waitFor(() => expect(state.setParties).toHaveBeenCalledWith(10, []))
  })
})
