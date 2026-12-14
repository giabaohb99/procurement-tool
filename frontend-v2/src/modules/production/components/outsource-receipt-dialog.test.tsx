import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { OUTSOURCE_ORDER_STATUS_CODE as S } from '@/shared/constants/statuses'
import type { OutsourceOrder } from '../types/outsource-order'
import { OutsourceReceiptDialog } from './outsource-receipt-dialog'

const apiPost = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: vi.fn(),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPut: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  //  Bản rút gọn đủ dùng: đọc câu trong phong bì lỗi như bản thật.
  extractErrorMessage: (e: { response?: { data?: { error?: { message?: string } } } }) =>
    e?.response?.data?.error?.message ?? 'Có lỗi xảy ra',
}))
const toastError = vi.fn()
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (...a: unknown[]) => toastError(...a), warning: vi.fn() } }))

const order = {
  id: 7,
  code: 'LGC2612001',
  status: S.IN_PRODUCTION,
  qty: 1000,
  qty_produced: 1000,
  unit: 'Chai',
  carton_qty: 24,
  tolerance_pct: 5,
} as OutsourceOrder

const conflict = (status: number, message: string) => ({ response: { status, data: { success: false, error: { message } } } })

function renderDialog() {
  const onClose = vi.fn()
  render(
    <QueryClientProvider client={new QueryClient()}>
      <OutsourceReceiptDialog order={order} onClose={onClose} />
    </QueryClientProvider>,
  )
  return { onClose }
}

beforeEach(() => {
  apiPost.mockReset()
  toastError.mockReset()
})

describe('OutsourceReceiptDialog — 409 vượt dung sai', () => {
  it('lần đầu bị 409 dung sai: hiện câu của máy chủ + ô nhận dư, nút gửi khóa tới khi tick, gửi lại kèm accept_over', async () => {
    const user = userEvent.setup()
    apiPost
      .mockRejectedValueOnce(conflict(409, 'Tổng SL NCC làm (1100) vượt dung sai 5% của lệnh (1000)'))
      .mockResolvedValueOnce({ ...order })
    const { onClose } = renderDialog()

    await user.type(screen.getByLabelText(/SL có hàng/), '100')
    await user.click(screen.getByRole('button', { name: 'Ghi báo có hàng' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('vượt dung sai 5%')
    const retry = screen.getByRole('button', { name: 'Ghi nhận dư' })
    expect(retry).toBeDisabled()
    expect(apiPost.mock.calls[0][1]).toMatchObject({ qty: 100, accept_over: false })

    await user.click(screen.getByLabelText('Kinh doanh đồng ý nhận dư'))
    expect(retry).toBeEnabled()
    await user.click(retry)

    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(2))
    expect(apiPost.mock.calls[1][1]).toMatchObject({ qty: 100, accept_over: true })
    await waitFor(() => expect(onClose).toHaveBeenCalled())
  })

  it('409 vì kho NCC thiếu vật tư: chỉ báo lỗi, KHÔNG mở ô nhận dư', async () => {
    const user = userEvent.setup()
    apiPost.mockRejectedValueOnce(conflict(409, 'Kho NCC không đủ vật tư CHAI01'))
    renderDialog()

    await user.type(screen.getByLabelText(/SL có hàng/), '10')
    await user.click(screen.getByRole('button', { name: 'Ghi báo có hàng' }))

    await waitFor(() => expect(toastError).toHaveBeenCalledWith('Kho NCC không đủ vật tư CHAI01'))
    expect(screen.queryByLabelText('Kinh doanh đồng ý nhận dư')).not.toBeInTheDocument()
  })

  it('sửa SL sau khi bị 409 thì bỏ câu cũ — số mới phải được máy chủ so lại từ đầu', async () => {
    const user = userEvent.setup()
    apiPost.mockRejectedValueOnce(conflict(409, 'Tổng SL vượt dung sai 5%'))
    renderDialog()

    const qty = screen.getByLabelText(/SL có hàng/)
    await user.type(qty, '100')
    await user.click(screen.getByRole('button', { name: 'Ghi báo có hàng' }))
    await screen.findByRole('alert')

    await user.clear(qty)
    await user.type(qty, '20')
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Ghi báo có hàng' })).toBeEnabled()
  })

  it('SL bằng 0 thì nút gửi khóa', () => {
    renderDialog()
    expect(screen.getByRole('button', { name: 'Ghi báo có hàng' })).toBeDisabled()
  })
})
