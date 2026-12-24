import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Product } from '../types/product'
import { ProductBizStatusControl } from './product-biz-status-control'

const state = vi.hoisted(() => ({ canWrite: true, change: vi.fn(), error: vi.fn(), warning: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => state.canWrite }) }))
vi.mock('../api/product-status-api', () => ({ productStatusApi: { changeBizStatus: (...a: unknown[]) => state.change(...a) } }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m), warning: (m: string) => state.warning(m) } }))

const show = (over: Partial<Product> = {}, formDirty = false) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <ProductBizStatusControl product={{ id: 9, code: 'SP9', name: 'A', is_active: true, biz_status: 1, ...over } as Product} formDirty={formDirty} />
    </QueryClientProvider>,
  )
const openDialog = () => fireEvent.click(screen.getByRole('button', { name: 'Đổi trạng thái' }))
const submitButton = () => screen.getByRole('button', { name: 'Đổi trạng thái' })

describe('ProductBizStatusControl', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    state.canWrite = true
    state.change.mockResolvedValue({})
  })

  it('shows Tạm ngưng for a suspended code even though is_active is still true', () => {
    show({ biz_status: 2 })
    expect(screen.getByText('Tạm ngưng')).toBeInTheDocument()
    expect(screen.queryByText('Đang dùng')).toBeNull()
  })

  it('shows only the label without product.write', () => {
    state.canWrite = false
    show()
    expect(screen.getByText('Đang dùng')).toBeInTheDocument()
    expect(screen.queryByRole('button')).toBeNull()
  })

  it('asks for a reason before suspending, blank text does not count, then sends once on a double click', async () => {
    show()
    openDialog()
    expect(submitButton()).toBeDisabled()
    fireEvent.click(screen.getByRole('radio', { name: 'Tạm ngưng' }))
    fireEvent.change(screen.getByRole('textbox'), { target: { value: '   ' } })
    expect(submitButton()).toBeDisabled()
    fireEvent.change(screen.getByRole('textbox'), { target: { value: ' Chờ mẫu mới ' } })
    fireEvent.click(submitButton())
    fireEvent.click(submitButton())
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(state.change.mock.calls).toEqual([[9, 2, 'Chờ mẫu mới']])
  })

  it('needs no reason to put a stopped code back in use', async () => {
    show({ biz_status: 3, is_active: false })
    openDialog()
    fireEvent.click(screen.getByRole('radio', { name: 'Đang dùng' }))
    fireEvent.click(submitButton())
    await waitFor(() => expect(state.change).toHaveBeenCalledWith(9, 1, ''))
  })

  it('keeps the dialog open and reports when the server refuses', async () => {
    state.change.mockRejectedValue(new Error('hỏng'))
    show({ biz_status: 3, is_active: false })
    openDialog()
    fireEvent.click(screen.getByRole('radio', { name: 'Đang dùng' }))
    fireEvent.click(submitButton())
    await waitFor(() => expect(state.error).toHaveBeenCalled())
    expect(screen.getByRole('dialog')).toBeInTheDocument()
  })

  it('refuses to open while the form has unsaved edits, so they are not lost', () => {
    show({}, true)
    openDialog()
    expect(state.warning).toHaveBeenCalled()
    expect(screen.queryByRole('dialog')).toBeNull()
  })
})
