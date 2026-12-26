import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { PRODUCT_DESIGN_STATUS } from '@/shared/constants/statuses'
import type { Product } from '../types/product'
import { PRODUCT_DESIGN_STATUS_MEANING } from '../utils/product-design-status'
import { ProductDesignStatusControl } from './product-design-status-control'

const state = vi.hoisted(() => ({ canWrite: true, post: vi.fn(), warning: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => state.canWrite }) }))
vi.mock('@/core/api', async (original) => ({ ...(await original<object>()), apiPost: (...a: unknown[]) => state.post(...a) }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: (m: string) => state.warning(m) } }))

const show = (over: Partial<Product> = {}, formDirty = false) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <ProductDesignStatusControl product={{ id: 9, code: 'SP9', name: 'A', is_active: true, item_role: 1, design_status: 3, ...over } as Product} formDirty={formDirty} />
    </QueryClientProvider>,
  )
const submitButton = () => screen.getByRole('button', { name: 'Đổi trạng thái' })

describe('ProductDesignStatusControl', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    state.canWrite = true
    state.post.mockResolvedValue({})
  })

  it('explains every status in the generated list', () => {
    expect(PRODUCT_DESIGN_STATUS.filter((o) => !PRODUCT_DESIGN_STATUS_MEANING[Number(o.value)])).toEqual([])
  })

  it('shows only the label without product.write, and nothing when it does not apply', () => {
    state.canWrite = false
    const { unmount } = show()
    expect(screen.getByText('Thiết kế: Đã duyệt')).toBeInTheDocument()
    expect(screen.queryByRole('button')).toBeNull()
    unmount()
    expect(show({ design_status: 0 }).container).toBeEmptyDOMElement()
  })

  it('offers only a button when not applicable, and stays out of the way for raw materials', () => {
    const { unmount } = show({ design_status: 0 })
    expect(screen.queryByText(/Không áp dụng/)).toBeNull()
    expect(screen.getByRole('button', { name: 'Đặt trạng thái thiết kế' })).toBeInTheDocument()
    unmount()
    expect(show({ design_status: 0, item_role: 2 }).container).toBeEmptyDOMElement()
  })

  it('needs no reason to move forward and sends once on a double click', async () => {
    show({ design_status: 0 })
    fireEvent.click(screen.getByRole('button', { name: 'Đặt trạng thái thiết kế' }))
    fireEvent.click(screen.getByRole('radio', { name: 'Đang thiết kế' }))
    fireEvent.click(submitButton())
    fireEvent.click(submitButton())
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(state.post.mock.calls.map((c) => c.slice(0, 2))).toEqual([['/api/products/9/status', { design_status: 1, note: '' }]])
  })

  it.each(['Cần in lại', 'Bỏ'])('asks for a reason before %s, like the server does', async (name) => {
    show()
    fireEvent.click(screen.getByRole('button', { name: 'Đổi thiết kế' }))
    fireEvent.click(screen.getByRole('radio', { name }))
    expect(submitButton()).toBeDisabled()
    fireEvent.change(screen.getByRole('textbox'), { target: { value: 'Sai màu' } })
    fireEvent.click(submitButton())
    await waitFor(() => expect(state.post).toHaveBeenCalledTimes(1))
    expect(state.post.mock.calls[0][1]).toMatchObject({ note: 'Sai màu' })
  })

  it('refuses to open while the form has unsaved edits', () => {
    show({}, true)
    fireEvent.click(screen.getByRole('button', { name: 'Đổi thiết kế' }))
    expect(state.warning).toHaveBeenCalled()
    expect(screen.queryByRole('dialog')).toBeNull()
  })
})
