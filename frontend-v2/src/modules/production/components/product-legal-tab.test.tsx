import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Product } from '../types/product'
import { ProductLegalTab } from './product-legal-tab'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  check: vi.fn(),
  detail: vi.fn(),
  link: vi.fn(),
  createRecord: vi.fn(),
  status: vi.fn(),
  confirm: vi.fn(),
  error: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/legal-api', () => ({
  legalApi: {
    get: (...a: unknown[]) => state.detail(...a),
    checkProduct: (...a: unknown[]) => state.check(...a),
    createRecord: (...a: unknown[]) => state.createRecord(...a),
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
    product_id: 7, display: 4, label: 'Sắp hết hạn', warning: 'Giấy Ủy quyền UQ-1 sắp hết hạn ngày 01/03/2027 (hồ sơ số 1)', decided_record_id: 10,
    records: [{ id: 10, record_no: 1, biz_status: 1, state: 2, state_label: 'Sắp hết hạn', applies: true, excluded_by: [], documents: [{ id: 1, doc_type: 1, doc_no: 'UQ-1', valid_to: '2027-03-01', state: 2, state_label: 'Sắp hết hạn' }] }, { id: 11, record_no: 2, biz_status: 1, state: 1, state_label: 'Còn hạn', applies: false, excluded_by: ['processor'], documents: [] }],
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
  for (const m of [state.check, state.detail, state.link, state.createRecord, state.status, state.confirm, state.error]) m.mockReset()
  state.check.mockResolvedValue(checkResult)
  state.detail.mockResolvedValue({ records: [{ id: 10, parties: [{ party_role: 2, party_name: 'CÔNG TY A' }] }, { id: 11, parties: [], scopes: [{ id: 1, supplier_id: 4, supplier_name: 'XƯỞNG B' }] }] })
})

describe('ProductLegalTab', () => {
  it('opening the tab calls legal-checks exactly once with the single product', async () => {
    renderTab()
    expect((await screen.findAllByText('Sắp hết hạn')).length).toBeGreaterThan(0)
    expect(state.check).toHaveBeenCalledTimes(1)
    expect(state.check).toHaveBeenCalledWith(7)
  })

  it('answers first: a verdict sentence naming the document, then the company and papers of the deciding record', async () => {
    renderTab()
    expect(await screen.findByText('Giấy tờ sắp hết hạn')).toBeInTheDocument()
    expect(screen.getByText(/Hết hạn sớm nhất: Ủy quyền, ngày 01\/03\/2027/)).toBeInTheDocument()
    expect(await screen.findByText('CÔNG TY A')).toBeInTheDocument()
    expect(screen.getByText('UQ-1')).toBeInTheDocument()
    expect(screen.getByText('Hồ sơ không dùng cho mã này')).toBeInTheDocument()
    expect(screen.getByText('Chỉ dùng cho nơi gia công XƯỞNG B')).toBeInTheDocument()
  })

  it('never shows Không áp dụng next to a machine verdict when nobody has marked the product', async () => {
    renderTab(product({ legal_status: 0, legal_status_label: 'Không áp dụng' }))
    await screen.findByText('Giấy tờ sắp hết hạn')
    expect(screen.getByText('Chưa đánh dấu')).toBeInTheDocument()
    expect(screen.queryByText('Không áp dụng', { selector: '.font-medium' })).not.toBeInTheDocument()
  })

  it('still shows the papers when the company lookup fails', async () => {
    state.detail.mockRejectedValue(new Error('mạng'))
    renderTab()
    expect(await screen.findByText('Hồ sơ số 1')).toBeInTheDocument()
    expect(screen.getByText('UQ-1')).toBeInTheDocument()
  })

  it('says what to do when the name has records but none applies, instead of the raw server sentence', async () => {
    state.check.mockResolvedValue({
      '7': { product_id: 7, display: 8, label: 'Chưa có hồ sơ áp dụng', warning: 'Chưa có hồ sơ pháp lý nào áp dụng cho mã này (loại bởi: mã)',
        records: [{ id: 10, record_no: 1, biz_status: 1, state: 0, state_label: '', applies: false, excluded_by: ['product'], documents: [{ id: 1, doc_type: 1, doc_no: 'UQ-1', valid_to: '2030-01-01', state: 1, state_label: 'Còn hạn' }] }] },
    })
    state.detail.mockResolvedValue({ records: [{ id: 10, parties: [], scopes: [{ id: 1, product_id: 8, product_code: 'SP8' }] }] })
    renderTab()
    expect(await screen.findByText(/thêm mã này vào Phạm vi sử dụng/)).toBeInTheDocument()
    expect(await screen.findByText('Chỉ dùng cho mã SP8')).toBeInTheDocument()
    //  Giấy của hồ sơ không dùng được mà hiện nhãn xanh *Còn hạn* thì đọc trái với câu kết luận.
    expect(screen.queryByText('Còn hạn')).not.toBeInTheDocument()
    expect(screen.queryByText(/loại bởi/)).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Mở hồ sơ số 1' }).getAttribute('href')).toMatch(/#record-10$/)
  })

  it('without legal_name.write there is no attach, change, unlink or status button', async () => {
    renderTab()
    await screen.findByText('Giấy tờ sắp hết hạn')
    for (const name of [/Đổi tên/, /Bỏ tên/, /Gắn tên/, /Đổi trạng thái pháp lý/]) expect(screen.queryByRole('button', { name })).not.toBeInTheDocument()
  })

  it('a product with no name shows the attach button and the old text on the product', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    renderTab(product({ legal_name_id: null }))
    expect(await screen.findByRole('button', { name: 'Gắn tên' })).toBeInTheDocument()
    expect(screen.getByText(/Chưa gắn tên pháp lý/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Bỏ tên' })).not.toBeInTheDocument()
  })

  it('asks to add the name on finished goods, and says how a label uses its name', async () => {
    renderTab(product({ legal_name_id: null, item_role: 4, legal_status: 0, legal_status_label: 'Không áp dụng' }))
    expect(await screen.findByText('Chưa gắn tên pháp lý, cần bổ sung')).toBeInTheDocument()
    //  *Không áp dụng* chỉ là giá trị mặc định, đứng cạnh câu nhắc bổ sung thì đọc trái nhau.
    expect(screen.queryByText('Không áp dụng')).not.toBeInTheDocument()
    renderTab(product({ item_role: 1, item_group: 'Nhãn' }))
    expect(await screen.findByText('Nhãn này in tên')).toBeInTheDocument()
  })

  it('tells how to clean up a cap that was given a name by mistake', async () => {
    renderTab(product({ item_role: 1, item_group: 'Nắp' }))
    expect(await screen.findByText(/thường không cần tên pháp lý. Gắn nhầm thì bấm Bỏ tên/)).toBeInTheDocument()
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

  it('tells the user a name can hold several records and marks the one the verdict is based on', async () => {
    renderTab()
    expect(await screen.findByText('Hồ sơ giấy tờ (2)')).toBeInTheDocument()
    expect(screen.getByText('Máy đang dựa vào')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Thêm hồ sơ' })).not.toBeInTheDocument()
  })

  it('adding a record from the product warns how many products share the name and posts to that name', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.create'])
    state.detail.mockResolvedValue({ product_count: 12, records: [] })
    state.createRecord.mockResolvedValue({ id: 99 })
    renderTab()
    expect(await screen.findByText(/dùng chung cho 12 mã/)).toBeInTheDocument()
    fireEvent.click(await screen.findByRole('button', { name: 'Thêm hồ sơ' }))
    const dialog = within(await screen.findByRole('dialog'))
    expect(dialog.getByText(/áp dụng cho cả 12 mã/)).toBeInTheDocument()
    fireEvent.click(dialog.getByRole('button', { name: 'Thêm hồ sơ' }))
    await waitFor(() => expect(state.createRecord).toHaveBeenCalledTimes(1))
    expect(state.createRecord.mock.calls[0][0]).toBe(5)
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
