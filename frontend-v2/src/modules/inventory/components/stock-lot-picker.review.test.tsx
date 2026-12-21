import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import { emptyLine } from '../utils/stock-doc-form'
import { getStockDocLineLayout, renderStockDocLineField, type StockDocLineFieldContext } from './stock-doc-line-fields'

/**
 * Rà độc lập cụm D lô (bao-CR-810, Agent 4 rà mã c0d11d925; biên bản `doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md` mục 9).
 * Bài đánh dấu `it.fails`: lỗi còn đó thì bài xanh; sửa xong bài đỏ báo bỏ dấu.
 */

const apiGet = vi.fn()
const apiPost = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'Lỗi máy chủ',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  apiGet.mockResolvedValue([])
})

describe('D1: tạo lô ở phiếu nhập tay lấy nơi làm ra từ đối tác của phiếu (08 mục 3.2)', () => {
  //  Chưa sửa: hộp chọn lô không biết đối tác của phiếu, tạo lô không có `supplier_id`. Lô N2612-01 của nhà cung cấp 7 nhận
  //  qua ĐMH và lô cùng số nhập tay từ chính nhà cung cấp đó thành hai lô khác nhau (khóa lô gồm nơi làm ra).
  it.fails('gửi supplier_id = partner_id của phiếu khi bấm Tạo lô', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue({ id: 30, lot_no: 'N2612-01', exp_date: null })
    const line = emptyLine({ product_id: 3, product_code: 'CHT9001', qty: 10 })
    const ctx = {
      layout: getStockDocLineLayout(STOCK_DOC_TYPE_CODE.RECEIPT, [line], true, false),
      editable: true,
      brands: [],
      units: [],
      rowLabel: 'dòng 1',
      entryOpen: false,
      onOpenEntry: vi.fn(),
      onCloseEntry: vi.fn(),
      update: vi.fn(),
      lotWarehouseId: 5,
      canSeeStock: true,
      //  Tên gợi ý cho ô mới của ngữ cảnh; người sửa đặt tên khác thì sửa bài theo.
      lotSupplierId: 7,
    } as StockDocLineFieldContext
    render(<QueryClientProvider client={new QueryClient()}>{renderStockDocLineField('lot', line, ctx)}</QueryClientProvider>)
    await user.click(screen.getByRole('button', { name: 'Lô dòng 1' }))
    await user.type(screen.getByLabelText('Số lô'), 'N2612-01')
    await user.click(screen.getByRole('button', { name: /Tạo lô N2612-01/ }))
    await waitFor(() => expect(apiPost).toHaveBeenCalled())
    expect(apiPost.mock.calls[0][1]).toMatchObject({ supplier_id: 7 })
  })
})
