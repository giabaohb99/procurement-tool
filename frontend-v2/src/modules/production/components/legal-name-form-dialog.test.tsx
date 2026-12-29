import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { LegalNameFormDialog } from './legal-name-form-dialog'

const state = vi.hoisted(() => ({ create: vi.fn(), update: vi.fn(), navigate: vi.fn(), error: vi.fn() }))

vi.mock('react-router-dom', async (orig) => ({ ...(await orig<Record<string, unknown>>()), useNavigate: () => state.navigate }))
vi.mock('../api/legal-api', () => ({ legalApi: { create: (...a: unknown[]) => state.create(...a), update: (...a: unknown[]) => state.update(...a) } }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m), warning: vi.fn() } }))

const renderDialog = (props: Partial<React.ComponentProps<typeof LegalNameFormDialog>> = {}) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <LegalNameFormDialog onClose={vi.fn()} {...props} />
      </MemoryRouter>
    </QueryClientProvider>,
  )

beforeEach(() => {
  state.create.mockReset()
  state.update.mockReset()
  state.navigate.mockReset()
  state.error.mockReset()
})

describe('LegalNameFormDialog', () => {
  it('create opens the new name page and double-click creates exactly one name', async () => {
    state.create.mockResolvedValue({ id: 31 })
    renderDialog()
    fireEvent.change(screen.getByLabelText(/^Tên pháp lý/), { target: { value: '  Tên mới  ' } })
    const button = screen.getByRole('button', { name: 'Tạo tên' })
    for (let i = 0; i < 5; i++) fireEvent.click(button)
    await waitFor(() => expect(state.navigate).toHaveBeenCalledWith('/production/legal-names/31'))
    expect(state.create).toHaveBeenCalledTimes(1)
    expect(state.create).toHaveBeenCalledWith({ name: 'Tên mới', code: '', category: 9, active_ingredient: '', note: '' })
  })

  it('a blank or whitespace-only name never reaches the server', () => {
    renderDialog()
    fireEvent.change(screen.getByLabelText(/^Tên pháp lý/), { target: { value: '   ' } })
    expect(screen.getByRole('button', { name: 'Tạo tên' })).toBeDisabled()
    expect(state.create).not.toHaveBeenCalled()
  })

  it('a duplicate name shows the server sentence verbatim and does not navigate', async () => {
    const sentence = 'Đã có tên pháp lý "Tên mới" (trùng sau khi bỏ dấu, không phân biệt hoa thường)'
    state.create.mockRejectedValue({ response: { status: 400, data: { message: sentence, error: { message: sentence } } } })
    renderDialog()
    fireEvent.change(screen.getByLabelText(/^Tên pháp lý/), { target: { value: 'Tên mới' } })
    fireEvent.click(screen.getByRole('button', { name: 'Tạo tên' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith(sentence))
    expect(state.navigate).not.toHaveBeenCalled()
  })

  it('Enter inside a box does not save', () => {
    renderDialog()
    fireEvent.change(screen.getByLabelText(/^Tên pháp lý/), { target: { value: 'Tên' } })
    fireEvent.keyDown(screen.getByLabelText(/^Tên pháp lý/), { key: 'Enter' })
    expect(state.create).not.toHaveBeenCalled()
  })

  it('edit sends only the changed boxes, and nothing when nothing changed', async () => {
    const onClose = vi.fn()
    const name = { id: 5, code: 'PL-5', name: 'Tên cũ', category: 2, category_label: 'Phân bón', active_ingredient: 'ABC', note: '', is_active: true, record_count: 0, product_count: 0, lessee_names: '' }
    state.update.mockResolvedValue({})
    renderDialog({ name, onClose })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(onClose).toHaveBeenCalled())
    expect(state.update).not.toHaveBeenCalled()
  })

  it('edit with a changed name sends only the name', async () => {
    const name = { id: 5, code: 'PL-5', name: 'Tên cũ', category: 2, category_label: 'Phân bón', active_ingredient: 'ABC', note: '', is_active: true, record_count: 0, product_count: 0, lessee_names: '' }
    state.update.mockResolvedValue({})
    renderDialog({ name })
    fireEvent.change(screen.getByLabelText(/^Tên pháp lý/), { target: { value: 'Tên mới' } })
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(state.update).toHaveBeenCalledWith(5, { name: 'Tên mới' }))
  })
})
