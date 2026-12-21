import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { StockProductPicker } from './stock-product-picker'

const apiGet = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
}))

const PRODUCTS = { items: [{ id: 1, code: 'VT01', name: 'Vật tư một', unit: 'Cái', stock_unit_id: 3 }] }
const badGateway = () => Promise.reject({ response: { status: 502 } })

function renderPicker() {
  //  Bài kiểm tắt bộ thử lại chung (2 lần cho lỗi 5xx) để thấy ngay trạng thái lỗi.
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <StockProductPicker code="" name="" onPick={vi.fn()} ariaLabel="Mã hàng dòng 1" />
    </QueryClientProvider>,
  )
  fireEvent.click(screen.getByRole('button', { name: 'Mã hàng dòng 1' }))
}

function productCalls() {
  return apiGet.mock.calls.filter(([url]) => url === '/api/products').length
}

//  Demo dev 21/12: máy chủ trả 502 lúc dev khởi động lại, ô báo *Không tải được danh mục hàng* rồi gõ lại đúng chữ cũ không gọi lại.
describe('StockProductPicker when the server fails', () => {
  beforeEach(() => {
    apiGet.mockReset()
  })

  it('offers Thử lại, which calls the server again and shows the products', async () => {
    apiGet.mockImplementationOnce(badGateway).mockResolvedValue(PRODUCTS)
    renderPicker()
    expect(await screen.findByText('Không tải được danh mục hàng.')).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }))
    expect(await screen.findByText('VT01')).toBeInTheDocument()
    expect(screen.queryByText('Không tải được danh mục hàng.')).not.toBeInTheDocument()
    expect(productCalls()).toBe(2)
  })

  it('calls again when the user retypes the same keyword, without deleting a character first', async () => {
    apiGet.mockImplementation(badGateway)
    renderPicker()
    const box = screen.getByPlaceholderText('Gõ mã hoặc tên hàng…')
    fireEvent.change(box, { target: { value: 'VT' } })
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/products', expect.objectContaining({ params: expect.objectContaining({ search: 'VT' }) })))
    expect(await screen.findByText('Không tải được danh mục hàng.')).toBeInTheDocument()
    const before = productCalls()

    //  Máy chủ đã lên lại; người dùng xóa rồi gõ lại đúng chữ cũ trong lúc chờ (khóa tìm không đổi).
    apiGet.mockResolvedValue(PRODUCTS)
    fireEvent.change(box, { target: { value: 'V' } })
    fireEvent.change(box, { target: { value: 'VT' } })
    expect(await screen.findByText('VT01')).toBeInTheDocument()
    expect(productCalls()).toBeGreaterThan(before)
  })
})
