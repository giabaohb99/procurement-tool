import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { apiGet, apiPut } from '@/core/api'
import { LegalNamePickerDialog } from './legal-name-picker-dialog'

vi.mock('@/core/api', async (original) => ({ ...(await original<object>()), apiGet: vi.fn(), apiPut: vi.fn() }))

const name = (id: number, label: string, over = {}) => ({
  id, code: `PL${id}`, name: label, category: 2, category_label: 'Phân bón', active_ingredient: '', note: '', is_active: true, record_count: 0, product_count: 0, ...over,
})

function show(current: { id: number; name: string } | null = null) {
  const onClose = vi.fn()
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <LegalNamePickerDialog productId={7} productLabel="HH01" current={current} onClose={onClose} />
    </QueryClientProvider>,
  )
  return onClose
}

describe('LegalNamePickerDialog', () => {
  beforeEach(() => {
    vi.mocked(apiPut).mockReset().mockResolvedValue({ changed: 1 })
    vi.mocked(apiGet).mockReset().mockResolvedValue({ total: 2, items: [name(1, 'Đạm xanh', { record_count: 2 }), name(2, 'Lân đỏ', { active_ingredient: 'Kali humat' })] })
  })

  it('shows every name as soon as the box opens, without typing', async () => {
    const user = userEvent.setup()
    show()
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    expect(await screen.findByText('Đạm xanh')).toBeInTheDocument()
    expect(screen.getByText('Lân đỏ')).toBeInTheDocument()
    expect(screen.getByText('Phân bón · 2 hồ sơ')).toBeInTheDocument()
  })

  it('still narrows by active ingredient and links the picked name', async () => {
    const user = userEvent.setup()
    const onClose = show({ id: 1, name: 'Đạm xanh' })
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    await user.type(screen.getByPlaceholderText(/hoạt chất/), 'kali')
    await user.click(await screen.findByText('Lân đỏ'))
    await user.click(screen.getByRole('button', { name: 'Đổi tên' }))
    await vi.waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(JSON.stringify(vi.mocked(apiPut).mock.calls[0])).toContain('"legal_name_id":2')
  })

  it('keeps showing the current name when it is no longer in the list', async () => {
    const user = userEvent.setup()
    show({ id: 99, name: 'Tên đã ngưng' })
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    expect(await screen.findByText('Đạm xanh')).toBeInTheDocument()
    expect(screen.getAllByText('Tên đã ngưng').length).toBe(2)
  })

  it('says so when the list cannot be loaded', async () => {
    vi.mocked(apiGet).mockRejectedValue(new Error('x'))
    const user = userEvent.setup()
    show()
    await user.click(screen.getByRole('combobox', { name: 'Tên pháp lý' }))
    expect(await screen.findByText(/Chưa tải được danh sách/)).toBeInTheDocument()
  })
})
