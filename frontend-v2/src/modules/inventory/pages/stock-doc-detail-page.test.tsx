import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockDoc } from '../types/stock-doc'
import { StockDocDetailPage } from './stock-doc-detail-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiPatch = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

function draftDoc(over: Partial<StockDoc> = {}): StockDoc {
  return {
    id: 5,
    code: 'PN2612-00005',
    doc_no: null,
    doc_type: 1,
    status: 1,
    doc_date: '2026-12-11',
    reason_id: 7,
    company_id: 2,
    warehouse_id: 32,
    warehouse_name: 'Kho VTBB',
    to_warehouse_id: null,
    partner_id: null,
    reverses_doc_id: null,
    source_code: '',
    invoice_no: '',
    ext_order_code: '',
    sales_order_code: '',
    cost_note: '',
    driver_name: '',
    vehicle_no: '',
    receiver_name: '',
    deliverer_name: '',
    delivery_address: '',
    note: '',
    print_note: '',
    updated_at: '2026-12-11T06:00:00',
    can_see_value: true,
    lines: [
      {
        id: 85,
        line_no: 1,
        product_id: 6356,
        product_code: 'NHG4680',
        product_name: 'Nhãn',
        unit_name: 'Cái',
        brand_id: 6,
        condition: 1,
        lot_id: null,
        to_brand_id: null,
        to_condition: null,
        qty: 10,
        aged_from: '2026-05-05',
        note: '',
      },
    ],
    ...over,
  }
}

function renderPage() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={['/inventory/docs/5']}>
        <Routes>
          <Route path="/inventory/docs/:id" element={<StockDocDetailPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  apiPatch.mockReset()
  apiGet.mockImplementation((url: string) =>
    Promise.resolve(url === '/api/stock/docs/5' ? draftDoc() : { total: 0, items: [] }),
  )
  //  Lưu xong máy chủ trả phiếu có `updated_at` MỚI — đúng điều làm biểu mẫu dựng lại trước đây.
  apiPatch.mockImplementation(() => Promise.resolve(draftDoc({ note: 'sửa', updated_at: '2026-12-11T07:00:00' })))
  apiPost.mockImplementation(() =>
    Promise.resolve({
      posted: false,
      errors: [],
      warnings: [{ rule: 3, level: 'warning', message: 'Dòng NHG4680 chưa có giá.' }],
      lines: [{ line_id: 85, line_no: 1, product_id: 6356, warehouse_id: 32, brand_id: 6, condition: 1, qty_before: 0, qty_change: 10, qty_after: 10 }],
    }),
  )
})

describe('StockDocDetailPage', () => {
  it('keeps the confirm dialog open when confirming a doc with unsaved edits', async () => {
    //  Lỗi lượt rà 11/12/2026: sửa dở rồi bấm Xác nhận thì phiếu được lưu, biểu mẫu dựng lại theo `updated_at` mới và hộp
    //  xác nhận vừa mở biến mất.
    renderPage()
    const note = await screen.findByLabelText('Ghi chú')
    fireEvent.change(note, { target: { value: 'sửa' } })
    fireEvent.click(screen.getByRole('button', { name: /Xác nhận/ }))

    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByText('Dòng NHG4680 chưa có giá.')).toBeInTheDocument()
    expect(within(dialog).getByRole('button', { name: 'Đồng ý xác nhận' })).toBeInTheDocument()
    expect(apiPatch).toHaveBeenCalledTimes(1)
    //  Lưu kèm dòng cũ giữ nguyên ngày hàng về (máy chủ chỉ ghi ô được gửi).
    const payload = apiPatch.mock.calls[0][1] as { note: string; lines: Record<string, unknown>[] }
    expect(payload.note).toBe('sửa')
    expect(payload.lines[0]).toMatchObject({ id: 85, aged_from: '2026-05-05' })
  })
})
