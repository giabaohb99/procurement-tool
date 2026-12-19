import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ReceivingReceipt } from '../types/receiving'
import { ReceiptCorrectDialog } from './receipt-correct-dialog'

const apiPost = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), warning: vi.fn(), error: vi.fn() } }))

/** Hộp *Sửa số nhận* (A1 19/12, PO00385): chỉ nhập số mới và lý do; máy chủ hủy lần cũ rồi ghi lần mới. */
function receipt(over: Partial<ReceivingReceipt> = {}): ReceivingReceipt {
  return {
    doc_id: 20,
    doc_no: 'PN00020',
    doc_date: '2026-12-18',
    status: 2,
    qty: 60,
    warehouse_code: 'GCBD',
    warehouse_name: 'Kho GCBD',
    is_defect: false,
    source: 2,
    source_label: 'Thủ kho ghi',
    kind: 'NHAP_MUA',
    created_by_name: 'Thủ kho A',
    can_cancel: true,
    ...over,
  }
}

function renderDialog() {
  const onOpenChange = vi.fn()
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <ReceiptCorrectDialog open onOpenChange={onOpenChange} receipt={receipt()} unit="Kiện" />
    </QueryClientProvider>,
  )
  return onOpenChange
}

beforeEach(() => {
  apiPost.mockReset()
})

describe('ReceiptCorrectDialog', () => {
  it('sends the new quantity and reason once, even on a double click, then closes', async () => {
    const user = userEvent.setup()
    let resolve: (value: unknown) => void = () => {}
    apiPost.mockReturnValue(new Promise((r) => (resolve = r)))
    const onOpenChange = renderDialog()
    const input = screen.getByLabelText('Số nhận mới (Kiện)')
    await user.clear(input)
    await user.type(input, '45')
    await user.type(screen.getByLabelText('Lý do sửa'), 'đếm lại')
    const button = screen.getByRole('button', { name: 'Sửa số nhận' })
    await user.dblClick(button)
    expect(apiPost).toHaveBeenCalledTimes(1)
    expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/receipts/20/correct', { qty: 45, reason: 'đếm lại' })
    resolve({ doc_id: 30, doc_no: 'PN00030', posted: true, warnings: [], sync_errors: [], delivery_id: 11 })
    await waitFor(() => expect(onOpenChange).toHaveBeenCalledWith(false))
  })

  it('blocks an unchanged quantity or a missing reason without calling the server', async () => {
    const user = userEvent.setup()
    renderDialog()
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Số mới bằng số đang ghi')
    expect(alert).toHaveTextContent('Phải ghi lý do sửa')
    expect(apiPost).not.toHaveBeenCalled()
  })
})
