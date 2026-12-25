import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { makeRecord } from '../utils/legal-test-fixtures'
import { AllowedProcessorAddButton } from './allowed-processor-add-button'

const state = vi.hoisted(() => ({ perms: new Set<string>(), get: vi.fn(), setScopes: vi.fn(), error: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/legal-api', () => ({
  legalApi: {
    list: () => Promise.resolve({ total: 1, items: [{ id: 9, code: 'T9', name: 'Tên Z', active_ingredient: '', record_count: 1 }] }),
    get: (...a: unknown[]) => state.get(...a),
    setScopes: (...a: unknown[]) => state.setScopes(...a),
  },
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m) } }))
vi.mock('../hooks/use-legal-ref-options', () => ({
  useLegalRefOptions: () => ({ brandOptions: [], companyOptions: [], canBrands: true, canCompanies: true }),
  useLegalProcessorOptions: () => ({ options: [{ value: '11', label: 'Nơi 11' }], isError: false }),
}))
vi.mock('../hooks/use-bom-component-search', () => ({ useBomComponentSearch: () => ({ products: [] }) }))

const scope = (over: object) => ({ id: 1, brand_id: null, company_id: null, supplier_id: null, product_id: null, relation_type: 0, relation_type_label: '', note: '', ...over })
const record = (over: object = {}) => makeRecord({ id: 5, legal_name_id: 9, record_no: 1, is_active: true, scopes: [], ...over })
const show = () => render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><AllowedProcessorAddButton /></QueryClientProvider>)

async function pick(box: string, option: RegExp) {
  await userEvent.click(await screen.findByRole('combobox', { name: box }))
  await userEvent.click(await screen.findByRole('button', { name: option }))
}
async function openAndPickName() {
  await userEvent.click(screen.getByRole('button', { name: 'Thêm' }))
  await pick('Tên pháp lý cần thêm', /Tên Z/)
}
const save = () => screen.getByRole('button', { name: 'Thêm' })

beforeEach(() => {
  state.perms = new Set(['legal_name.read', 'legal_name.write', 'legal_name.create'])
  state.get.mockReset().mockResolvedValue({ id: 9, records: [record()] })
  state.setScopes.mockReset().mockResolvedValue({})
  state.error.mockReset()
})

describe('AllowedProcessorAddDialog', () => {
  it('has no add button without legal_name.write', () => {
    state.perms = new Set(['bom.read', 'legal_name.read'])
    show()
    expect(screen.queryByRole('button')).toBeNull()
  })

  it('appends to the LATEST scopes, so a scope added by someone else meanwhile is not wiped', async () => {
    state.get.mockResolvedValueOnce({ id: 9, records: [record({ scopes: [scope({ id: 1, brand_id: 3 })] })] })
    state.get.mockResolvedValue({ id: 9, records: [record({ scopes: [scope({ id: 1, brand_id: 3 }), scope({ id: 2, supplier_id: 77, relation_type: 2 })] })] })
    show()
    await openAndPickName()
    await pick('Nơi gia công cần thêm', /Nơi 11/)
    await waitFor(() => expect(save()).toBeEnabled())
    await userEvent.click(save())
    await waitFor(() => expect(state.setScopes).toHaveBeenCalledTimes(1))
    const [id, items] = state.setScopes.mock.calls[0]
    expect(id).toBe(5)
    expect(items).toHaveLength(3)
    expect(items[0]).toMatchObject({ id: 1, brand_id: 3 })
    expect(items[1]).toMatchObject({ id: 2, supplier_id: 77, relation_type: 2 })
    expect(items[2]).toMatchObject({ supplier_id: 11 })
    expect(items[2]).not.toHaveProperty('id')
  })

  it('blocks a processor the record already has', async () => {
    state.get.mockResolvedValue({ id: 9, records: [record({ scopes: [scope({ id: 2, supplier_id: 11 })] })] })
    show()
    await openAndPickName()
    await pick('Nơi gia công cần thêm', /Nơi 11/)
    expect(await screen.findByText(/Nơi này đã có trong hồ sơ số 1/)).toBeInTheDocument()
    expect(save()).toBeDisabled()
  })

  it('warns that an unrestricted record becomes restricted', async () => {
    show()
    await openAndPickName()
    expect(await screen.findByRole('note')).toHaveTextContent('đang không giới hạn nơi làm')
  })

  it('makes the user choose when the name has several records, and never offers a stopped one', async () => {
    state.get.mockResolvedValue({ id: 9, records: [record(), record({ id: 6, record_no: 2 }), record({ id: 7, record_no: 3, is_active: false })] })
    show()
    await openAndPickName()
    await pick('Nơi gia công cần thêm', /Nơi 11/)
    expect(save()).toBeDisabled()
    await userEvent.click(screen.getByRole('combobox', { name: 'Hồ sơ' }))
    expect(await screen.findAllByRole('button', { name: /^Hồ sơ số/ })).toHaveLength(2)
    await userEvent.click(screen.getByRole('button', { name: /^Hồ sơ số 2/ }))
    await userEvent.click(save())
    await waitFor(() => expect(state.setScopes.mock.calls[0]?.[0]).toBe(6))
  })

  it('offers to add a record when the name has none', async () => {
    state.get.mockResolvedValue({ id: 9, records: [] })
    show()
    await openAndPickName()
    expect(await screen.findByRole('button', { name: 'Thêm hồ sơ' })).toBeInTheDocument()
  })
})
