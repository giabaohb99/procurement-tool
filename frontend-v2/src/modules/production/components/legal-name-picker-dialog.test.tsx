import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiGet, apiPost, apiPut } from '@/core/api'
import { LegalNamePickerDialog } from './legal-name-picker-dialog'

vi.mock('@/core/api', async (original) => ({ ...(await original<object>()), apiGet: vi.fn(), apiPost: vi.fn(), apiPut: vi.fn() }))

const name = (id: number, label: string, over = {}) => ({
  id, code: `PL${id}`, name: label, category: 2, category_label: 'Phân bón', active_ingredient: '', note: '', is_active: true, record_count: 0, product_count: 0, lessee_names: '', ...over,
})

function Where() {
  const { pathname } = useLocation()
  return pathname === '/' ? null : <p>Trang {pathname}</p>
}

function show(attachedIds: number[] = [], canCreate = false) {
  const onClose = vi.fn()
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter>
        <LegalNamePickerDialog productId={7} productLabel="HH01" attachedIds={attachedIds} canCreate={canCreate} onClose={onClose} />
        <Where />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return onClose
}

describe('LegalNamePickerDialog', () => {
  beforeEach(() => {
    vi.mocked(apiPut).mockReset().mockResolvedValue({ changed: 1 })
    vi.mocked(apiGet).mockReset().mockResolvedValue({ total: 2, items: [name(1, 'Đạm xanh', { record_count: 1, lessee_names: 'CÔNG TY A' }), name(3, 'Đạm xanh', { record_count: 1, lessee_names: 'CÔNG TY B' }), name(2, 'Lân đỏ', { active_ingredient: 'Kali humat' })] })
  })

  it('tells same-name entries apart by the company, and hides the ones already attached', async () => {
    const user = userEvent.setup()
    show([2])
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    expect(await screen.findByText('CÔNG TY A · Phân bón · PL1')).toBeInTheDocument()
    expect(screen.getByText('CÔNG TY B · Phân bón · PL3')).toBeInTheDocument()
    expect(screen.queryByText('Lân đỏ')).not.toBeInTheDocument()
  })

  it('attaches several names in one go, one request each', async () => {
    const user = userEvent.setup()
    const onClose = show()
    expect(screen.getByRole('button', { name: 'Thêm pháp lý' })).toBeDisabled()
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    await user.click(await screen.findByText('CÔNG TY A · Phân bón · PL1'))
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    await user.type(screen.getByPlaceholderText(/hoạt chất/), 'kali')
    await user.click(await screen.findByText('Lân đỏ'))
    await user.click(screen.getByRole('button', { name: 'Thêm 2 pháp lý' }))
    await vi.waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(vi.mocked(apiPut).mock.calls.map((c) => c[1])).toEqual([{ product_ids: [7], legal_name_id: 1 }, { product_ids: [7], legal_name_id: 2 }])
  })

  it('keeps only the names not attached yet when one request fails', async () => {
    const user = userEvent.setup()
    vi.mocked(apiPut).mockResolvedValueOnce({ changed: 1 }).mockRejectedValueOnce(new Error('x'))
    const onClose = show()
    for (const label of ['CÔNG TY A · Phân bón · PL1', 'CÔNG TY B · Phân bón · PL3']) {
      await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
      await user.click(await screen.findByText(label))
    }
    await user.click(screen.getByRole('button', { name: 'Thêm 2 pháp lý' }))
    await vi.waitFor(() => expect(apiPut).toHaveBeenCalledTimes(2))
    expect(onClose).not.toHaveBeenCalled()
    expect(await screen.findAllByRole('listitem')).toHaveLength(1)
    expect(screen.getByRole('listitem')).toHaveTextContent('CÔNG TY B')
  })

  const quickCreate = async (user: ReturnType<typeof userEvent.setup>) => {
    vi.mocked(apiPost).mockReset().mockResolvedValue(name(9, 'Kali vàng'))
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    await user.type(screen.getByPlaceholderText(/hoạt chất/), 'Kali vàng')
    await user.click(await screen.findByRole('button', { name: /Kali vàng/ }))
  }

  it('quick create makes the name, attaches it to the product and opens its page', async () => {
    const user = userEvent.setup()
    const onClose = show([], true)
    await quickCreate(user)
    expect(await screen.findByText('Trang /production/legal-names/9')).toBeInTheDocument()
    expect(vi.mocked(apiPost).mock.calls[0][1]).toMatchObject({ name: 'Kali vàng' })
    expect(vi.mocked(apiPut).mock.calls.map((c) => c[1])).toEqual([{ product_ids: [7], legal_name_id: 9 }])
    expect(onClose).toHaveBeenCalled()
  })

  it('stays in the dialog with the new name picked when attaching fails', async () => {
    const user = userEvent.setup()
    vi.mocked(apiPut).mockReset().mockRejectedValue(new Error('x'))
    const onClose = show([], true)
    await quickCreate(user)
    expect(await screen.findByRole('listitem')).toHaveTextContent('Kali vàng')
    await vi.waitFor(() => expect(apiPut).toHaveBeenCalledTimes(1))
    expect(onClose).not.toHaveBeenCalled()
    expect(screen.queryByText(/^Trang /)).not.toBeInTheDocument()
  })

  it('offers no quick create without the right', async () => {
    const user = userEvent.setup()
    show()
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    await user.type(screen.getByPlaceholderText(/hoạt chất/), 'Kali vàng')
    expect(screen.queryByRole('button', { name: /Kali vàng/ })).not.toBeInTheDocument()
  })

  it('says so when the list cannot be loaded', async () => {
    vi.mocked(apiGet).mockRejectedValue(new Error('x'))
    const user = userEvent.setup()
    show()
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    expect(await screen.findByText(/Chưa tải được danh sách/)).toBeInTheDocument()
  })
})
