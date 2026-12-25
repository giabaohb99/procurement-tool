import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ReceivingDelivery } from '../types/receiving'
import { DeliveryQcDialog } from './delivery-qc-dialog'

const apiPatch = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: vi.fn(),
  apiPost: vi.fn(),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), warning: vi.fn(), error: vi.fn() } }))

function delivery(over: Partial<ReceivingDelivery> = {}): ReceivingDelivery {
  return {
    id: 11,
    delivery_no: 1,
    created_source: 1,
    created_source_label: 'Kế hoạch',
    warehouse_code: 'GCBD',
    effective_warehouse_code: 'GCBD',
    ship_qty: 100,
    po_unit: 'Thùng',
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    received_qty: 60,
    received_date: '2026-12-01',
    qc_result: 'Thiếu',
    receipt_count: 1,
    receipts: [],
    po_received_qty: 60,
    stock_qty: 60,
    pending_qty: 0,
    before_ledger_qty: 0,
    skipped_qty: 0,
    pending: [],
    is_mismatch: false,
    can_write: true,
    write_reasons: [],
    can_delete: false,
    ...over,
  }
}

function renderDialog(props: { delivery?: ReceivingDelivery; editQuantity?: boolean } = {}) {
  const onOpenChange = vi.fn()
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <DeliveryQcDialog
        open
        onOpenChange={onOpenChange}
        delivery={props.delivery ?? delivery()}
        editQuantity={props.editQuantity}
        today="2026-12-12"
      />
    </QueryClientProvider>,
  )
  return onOpenChange
}

beforeEach(() => {
  apiPatch.mockReset()
  apiPatch.mockResolvedValue({ delivery_id: 11, warnings: [] })
})

describe('DeliveryQcDialog (bao-CR-810)', () => {
  it('names the field Kiểm lúc giao and says it is not the Lab result (quản theo lô G1)', () => {
    renderDialog()
    expect(screen.getByLabelText('Kiểm lúc giao')).toBeInTheDocument()
    expect(screen.getByText(/không phải kết quả kiểm nghiệm của Lab/)).toBeInTheDocument()
    expect(screen.queryByText(/Kết quả kiểm/)).not.toBeInTheDocument()
  })

  it('clearing the QC result sends an empty string with the load-time base, not a missing field', async () => {
    const onOpenChange = renderDialog()
    await userEvent.clear(screen.getByLabelText('Kiểm lúc giao'))
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch).toHaveBeenCalledWith('/api/goods-receipt/deliveries/11', {
      base: { qc_result: 'Thiếu' },
      qc_result: '',
    })
    await waitFor(() => expect(onOpenChange).toHaveBeenCalledWith(false))
  })

  it('closes without a request when nothing changed', async () => {
    const onOpenChange = renderDialog()
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(onOpenChange).toHaveBeenCalledWith(false)
    expect(apiPatch).not.toHaveBeenCalled()
  })

  it('sends only the changed quantity with the base on a warehouse without stock ledger', async () => {
    renderDialog({ editQuantity: true })
    const qty = screen.getByLabelText(/Số nhận/)
    await userEvent.clear(qty)
    await userEvent.type(qty, '55')
    await userEvent.tab()
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1]).toEqual({
      base: { qc_result: 'Thiếu', received_qty: 60, received_date: '2026-12-01' },
      received_qty: 55,
    })
  })

  it('refuses a received date in the future before calling the server', async () => {
    renderDialog({ editQuantity: true, delivery: delivery({ received_date: '2026-12-20' }) })
    //  Ngày đang lưu đã ở tương lai (dữ liệu cũ): sửa ô khác cũng bị chặn để không gửi lên rồi ăn 400.
    await userEvent.type(screen.getByLabelText('Kiểm lúc giao'), 'x')
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Ngày nhận không được ở tương lai')).toBeInTheDocument()
    expect(apiPatch).not.toHaveBeenCalled()
  })
})
