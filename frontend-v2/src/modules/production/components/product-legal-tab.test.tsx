import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Product } from '../types/product'
import { ProductLegalTab } from './product-legal-tab'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  check: vi.fn(),
  link: vi.fn(),
  status: vi.fn(),
  confirm: vi.fn(),
  error: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/legal-api', () => ({
  legalApi: {
    checkProduct: (...a: unknown[]) => state.check(...a),
    linkProducts: (...a: unknown[]) => state.link(...a),
    changeProductLegalStatus: (...a: unknown[]) => state.status(...a),
    list: vi.fn().mockResolvedValue({ total: 0, items: [] }),
  },
}))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: (o: unknown) => state.confirm(o) }))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: (m: string) => state.error(m), warning: vi.fn() } }))

const product = (over: Partial<Product> = {}): Product => ({
  id: 7, code: 'SP7', name: 'Sản phẩm 7', is_active: true, legal_name: 'Tên chữ trên mã', legal_name_id: 5, legal_status: 2, legal_status_label: 'Đủ', ...over,
})
const checkResult = {
  '7': {
    product_id: 7, display: 4, label: 'Sắp hết hạn', warning: 'Giấy Ủy quyền UQ-1 sắp hết hạn ngày 01/03/2027 (hồ sơ số 1)',
    records: [{ id: 10, record_no: 1, biz_status: 1, state: 2, state_label: 'Sắp hết hạn', applies: true, excluded_by: [], documents: [] }, { id: 11, record_no: 2, biz_status: 1, state: 1, state_label: 'Còn hạn', applies: false, excluded_by: ['processor'], documents: [] }],
  },
}

const renderTab = (p = product()) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter>
        <ProductLegalTab product={p} />
      </MemoryRouter>
    </QueryClientProvider>,
  )

beforeEach(() => {
  state.perms = new Set(['legal_name.read'])
  for (const m of [state.check, state.link, state.status, state.confirm, state.error]) m.mockReset()
  state.check.mockResolvedValue(checkResult)
})

describe('ProductLegalTab', () => {
  it('opening the tab calls legal-checks exactly once with the single product', async () => {
    renderTab()
    expect((await screen.findAllByText('Sắp hết hạn')).length).toBeGreaterThan(0)
    expect(state.check).toHaveBeenCalledTimes(1)
    expect(state.check).toHaveBeenCalledWith(7)
  })

  it('shows the two labels under separate names, the warning sentence, and which record does not apply', async () => {
    renderTab()
    expect(await screen.findByText(/Giấy Ủy quyền UQ-1 sắp hết hạn/)).toBeInTheDocument()
    expect(screen.getByText('Tình trạng giấy tờ')).toBeInTheDocument()
    expect(screen.getByText('Trạng thái pháp lý')).toBeInTheDocument()
    expect(screen.getByText('Phạm vi của hồ sơ không có nơi gia công đang xét')).toBeInTheDocument()
  })

  it('says what to do when the name has records but none applies, instead of the raw server sentence', async () => {
    state.check.mockResolvedValue({
      '7': { product_id: 7, display: 8, label: 'Chưa có hồ sơ áp dụng', warning: 'Chưa có hồ sơ pháp lý nào áp dụng cho mã này (loại bởi: mã)',
        records: [{ id: 10, record_no: 1, biz_status: 1, state: 0, state_label: '', applies: false, excluded_by: ['product'], documents: [] }] },
    })
    renderTab()
    expect(await screen.findByText(/Mở hồ sơ để sửa phạm vi áp dụng/)).toBeInTheDocument()
    expect(screen.queryByText(/loại bởi/)).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Hồ sơ số 1/ }).getAttribute('href')).toMatch(/#record-10$/)
  })

  it('without legal_name.write there is no attach, change, unlink or status button', async () => {
    renderTab()
    await screen.findByText(/Giấy Ủy quyền/)
    for (const name of [/Đổi tên/, /Bỏ tên/, /Gắn tên/, /Đổi trạng thái pháp lý/]) expect(screen.queryByRole('button', { name })).not.toBeInTheDocument()
  })

  it('a product with no name shows the attach button and the old text on the product', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    renderTab(product({ legal_name_id: null }))
    expect(await screen.findByRole('button', { name: 'Gắn tên' })).toBeInTheDocument()
    expect(screen.getByText(/Chưa gắn tên pháp lý/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Bỏ tên' })).not.toBeInTheDocument()
  })

  it('Bỏ tên asks first with the sentence that the old text stays, and sends legal_name_id null only after yes', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    state.confirm.mockResolvedValueOnce(false).mockResolvedValueOnce(true)
    state.link.mockResolvedValue({ changed: 1, unchanged: 0, warning: '' })
    renderTab()
    fireEvent.click(await screen.findByRole('button', { name: 'Bỏ tên' }))
    await waitFor(() => expect(state.confirm).toHaveBeenCalledTimes(1))
    expect(state.confirm.mock.calls[0][0].message).toMatch(/Chữ tên pháp lý cũ vẫn giữ trên mã/)
    expect(state.link).not.toHaveBeenCalled()
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ tên' }))
    await waitFor(() => expect(state.link).toHaveBeenCalledWith([7], null))
  })

  it('the status dialog sends only legal_status and note, and shows the server sentence when the note is missing', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    state.status.mockRejectedValueOnce({ response: { status: 400, data: { message: 'Ghi chú là bắt buộc khi chuyển sang trạng thái xấu hơn', error: { message: 'Ghi chú là bắt buộc khi chuyển sang trạng thái xấu hơn' } } } })
    renderTab()
    fireEvent.click(await screen.findByRole('button', { name: 'Đổi trạng thái pháp lý' }))
    fireEvent.click(screen.getByRole('combobox', { name: 'Trạng thái pháp lý (người phụ trách đặt)' }))
    fireEvent.click(await screen.findByRole('option', { name: 'Thiếu giấy tờ' }))
    fireEvent.click(screen.getByRole('button', { name: 'Đổi trạng thái' }))
    await waitFor(() => expect(state.error).toHaveBeenCalledWith('Ghi chú là bắt buộc khi chuyển sang trạng thái xấu hơn'))
    expect(state.status).toHaveBeenCalledWith(7, 1, '')
    fireEvent.change(screen.getByLabelText(/Ghi chú/), { target: { value: 'Thiếu ủy quyền' } })
    state.status.mockResolvedValueOnce({})
    fireEvent.click(screen.getByRole('button', { name: 'Đổi trạng thái' }))
    await waitFor(() => expect(state.status).toHaveBeenLastCalledWith(7, 1, 'Thiếu ủy quyền'))
  })

  it('a failed check shows a sentence instead of a blank label and the tab still shows the name', async () => {
    state.check.mockRejectedValue(new Error('mạng'))
    renderTab()
    expect(await screen.findByText('Không kiểm được, thử tải lại')).toBeInTheDocument()
    expect(screen.getByText('Tên chữ trên mã')).toBeInTheDocument()
  })

  it('a product the check does not return (out of scope) shows Chưa có dữ liệu, not a crash', async () => {
    state.check.mockResolvedValue({})
    renderTab()
    expect(await screen.findByText('Chưa có dữ liệu')).toBeInTheDocument()
  })
})
