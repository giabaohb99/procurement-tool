import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ReceivingDelivery } from '../types/receiving'
import { StockFillDialog } from './stock-fill-dialog'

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

/** Hộp *Ghi vào sổ kho* (A1 chốt 19/12): số điền sẵn là phần lệch, sửa được nhưng không vượt. */
function delivery(over: Partial<ReceivingDelivery> = {}): ReceivingDelivery {
  return {
    id: 11,
    delivery_no: 1,
    created_source: 1,
    created_source_label: 'Kế hoạch',
    warehouse_code: 'GCBD',
    effective_warehouse_code: 'GCBD',
    ship_qty: 4032,
    po_unit: 'Kiện',
    unit_plan: { po_unit: 'Kiện', stock_unit: 'Kiện', needs_factor: false, suggested_factor: null },
    received_qty: 4032,
    received_date: '2026-12-01',
    qc_result: null,
    receipt_count: 0,
    receipts: [],
    po_received_qty: 4032,
    stock_qty: 0,
    pending_qty: 0,
    before_ledger_qty: 0,
    skipped_qty: 0,
    pending: [],
    is_mismatch: true,
    can_write: true,
    write_reasons: [],
    can_delete: false,
    stock_gap_qty: 4032,
    ...over,
  }
}

function renderDialog() {
  const onOpenChange = vi.fn()
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <StockFillDialog open onOpenChange={onOpenChange} delivery={delivery()} />
    </QueryClientProvider>,
  )
  return onOpenChange
}

beforeEach(() => {
  apiPost.mockReset()
})

describe('StockFillDialog', () => {
  it('prefills the gap and sends it once on a double click, then closes', async () => {
    const user = userEvent.setup()
    let resolve: (value: unknown) => void = () => {}
    apiPost.mockReturnValue(new Promise((r) => (resolve = r)))
    const onOpenChange = renderDialog()
    await user.dblClick(screen.getByRole('button', { name: 'Ghi vào sổ kho' }))
    expect(apiPost).toHaveBeenCalledTimes(1)
    expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/deliveries/11/stock-fill', { qty: 4032 })
    resolve({ delivery_id: 11, qty: 4032, sync_errors: [] })
    await waitFor(() => expect(onOpenChange).toHaveBeenCalledWith(false))
  })

  it('blocks a quantity above the gap without calling the server', async () => {
    const user = userEvent.setup()
    renderDialog()
    const input = screen.getByLabelText('Số ghi vào sổ kho (Kiện)')
    await user.clear(input)
    await user.type(input, '5000')
    await user.click(screen.getByRole('button', { name: 'Ghi vào sổ kho' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Không vượt phần đang lệch')
    expect(apiPost).not.toHaveBeenCalled()
  })
})
