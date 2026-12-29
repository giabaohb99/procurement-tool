import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { makeName, makeRecord } from '../utils/legal-test-fixtures'
import type { Product } from '../types/product'
import { ProductLegalTab } from './product-legal-tab'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  check: vi.fn(),
  names: vi.fn(),
  unlink: vi.fn(),
  createRecord: vi.fn(),
  confirm: vi.fn(),
  error: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/legal-api', () => ({
  legalApi: {
    listOfProduct: (...a: unknown[]) => state.names(...a),
    checkProduct: (...a: unknown[]) => state.check(...a),
    createRecord: (...a: unknown[]) => state.createRecord(...a),
    unlinkProduct: (...a: unknown[]) => state.unlink(...a),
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
    records: [{ id: 10, legal_name_id: 5, legal_name: 'Tên A', legal_name_code: 'PL-5', record_no: 1, biz_status: 1, state: 2, state_label: 'Sắp hết hạn', applies: true, excluded_by: [], documents: [{ id: 1, doc_type: 1, doc_no: 'UQ-1', valid_to: '2027-03-01', state: 2, state_label: 'Sắp hết hạn' }] }, { id: 11, legal_name_id: 6, legal_name: 'Tên A', legal_name_code: 'PL-5-2', record_no: 1, biz_status: 1, state: 1, state_label: 'Còn hạn', applies: false, excluded_by: ['processor'], documents: [] }],
  },
}

const scope = (over: object) => ({ id: 1, brand_id: null, company_id: null, supplier_id: null, product_id: null, relation_type: 0, relation_type_label: '', note: '', ...over })
const twoNames = () => [
  makeName({ id: 5, name: 'Tên A', lessee_names: 'CÔNG TY A', records: [makeRecord({ id: 10 })] }),
  makeName({ id: 6, name: 'Tên A', lessee_names: 'CÔNG TY B', records: [makeRecord({ id: 11, legal_name_id: 6, scopes: [scope({ supplier_id: 4, supplier_name: 'XƯỞNG B' })] })] }),
]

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
  for (const m of [state.check, state.names, state.unlink, state.createRecord, state.confirm, state.error]) m.mockReset()
  state.check.mockResolvedValue(checkResult)
  state.names.mockResolvedValue(twoNames())
})

/** Mở menu ba chấm của một dòng rồi chọn một mục. */
const pickRowAction = async (row: string | RegExp, action: string) => {
  await userEvent.click(await screen.findByRole('button', { name: row }))
  await userEvent.click(await screen.findByRole('menuitem', { name: action }))
}

describe('ProductLegalTab', () => {
  it('opening the tab calls legal-checks exactly once with the single product', async () => {
    renderTab()
    expect((await screen.findAllByText('Sắp hết hạn')).length).toBeGreaterThan(0)
    expect(state.check).toHaveBeenCalledTimes(1)
    expect(state.check).toHaveBeenCalledWith(7)
  })

  it('shows only the table: no overall verdict and no manual mark above it', async () => {
    renderTab()
    expect(await screen.findByText('CÔNG TY A')).toBeInTheDocument()
    for (const gone of [/Giấy tờ sắp hết hạn/, /đánh dấu/, /Tên đăng ký trên giấy tờ/, /Máy đang dựa vào/]) expect(screen.queryByText(gone)).not.toBeInTheDocument()
    expect(screen.getByText('UQ-1')).toBeInTheDocument()
    expect(screen.getByText('Không dùng cho mã này')).toBeInTheDocument()
    expect(screen.getByText('Chỉ dùng cho nơi gia công XƯỞNG B')).toBeInTheDocument()
  })

  it('still shows the papers when the company lookup fails', async () => {
    state.names.mockRejectedValue(new Error('mạng'))
    renderTab()
    expect(await screen.findByText('UQ-1')).toBeInTheDocument()
  })

  it('says who an unusable name is for, instead of the raw server sentence', async () => {
    state.check.mockResolvedValue({
      '7': { product_id: 7, display: 8, label: 'Chưa có hồ sơ áp dụng', warning: 'Chưa có hồ sơ pháp lý nào áp dụng cho mã này (loại bởi: mã)',
        records: [{ id: 10, legal_name_id: 5, legal_name: 'Tên A', legal_name_code: 'PL-5', record_no: 1, biz_status: 1, state: 0, state_label: '', applies: false, excluded_by: ['product'], documents: [{ id: 1, doc_type: 1, doc_no: 'UQ-1', valid_to: '2030-01-01', state: 1, state_label: 'Còn hạn' }] }] },
    })
    state.names.mockResolvedValue([makeName({ name: 'Tên A', records: [makeRecord({ scopes: [scope({ product_id: 8, product_code: 'SP8' })] })] })])
    renderTab()
    expect(await screen.findByText('Chỉ dùng cho mã SP8')).toBeInTheDocument()
    //  Giấy của hồ sơ không dùng được mà hiện nhãn xanh *Còn hạn* thì đọc thành mã đã có giấy.
    expect(screen.queryByText('Còn hạn')).not.toBeInTheDocument()
    expect(screen.queryByText(/loại bởi/)).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: /^Mở pháp lý Tên A/ }).getAttribute('href')).toMatch(/#record-10$/)
  })

  it('without legal_name.write there is no attach, change, or unlink button', async () => {
    renderTab()
    await screen.findByText('CÔNG TY A')
    for (const name of [/Thao tác pháp lý/, /Thêm pháp lý/]) expect(screen.queryByRole('button', { name })).not.toBeInTheDocument()
  })

  it('a product with no name shows the attach button and the old text on the product', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    renderTab(product({ legal_name_id: null }))
    expect(await screen.findByRole('button', { name: 'Thêm pháp lý' })).toBeInTheDocument()
    expect(screen.getByText(/Chưa gắn tên pháp lý/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Thao tác pháp lý/ })).not.toBeInTheDocument()
  })

  it('asks to add the name on finished goods', async () => {
    renderTab(product({ legal_name_id: null, item_role: 4, legal_status: 0, legal_status_label: 'Không áp dụng' }))
    expect(await screen.findByText('Chưa gắn tên pháp lý, cần bổ sung')).toBeInTheDocument()
  })

  it('tells how to clean up a cap that was given a name by mistake', async () => {
    renderTab(product({ item_role: 1, item_group: 'Nắp' }))
    expect(await screen.findByText(/thường không cần tên pháp lý. Gắn nhầm thì bấm nút ba chấm/)).toBeInTheDocument()
  })

  it('removing asks first, then removes only that legal name', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    state.confirm.mockResolvedValueOnce(false).mockResolvedValueOnce(true)
    state.unlink.mockResolvedValue({ changed: 1, unchanged: 0, warning: '' })
    renderTab()
    const row = 'Thao tác pháp lý Tên A · CÔNG TY B'
    await pickRowAction(row, 'Bỏ khỏi mã')
    await waitFor(() => expect(state.confirm).toHaveBeenCalledTimes(1))
    expect(state.confirm.mock.calls[0][0].message).toMatch(/Các pháp lý khác giữ nguyên/)
    expect(state.unlink).not.toHaveBeenCalled()
    await pickRowAction(row, 'Bỏ khỏi mã')
    await waitFor(() => expect(state.unlink).toHaveBeenCalledWith(7, 6))
  })

  it('removing the last legal name says the old text stays on the product', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.write'])
    state.names.mockResolvedValue([makeName({ records: [] })])
    state.check.mockResolvedValue({ '7': { product_id: 7, display: 2, label: 'Đủ', warning: '', records: [] } })
    state.confirm.mockResolvedValue(false)
    renderTab()
    await pickRowAction(/^Thao tác pháp lý/, 'Bỏ khỏi mã')
    await waitFor(() => expect(state.confirm.mock.calls[0][0].message).toMatch(/Chữ tên pháp lý cũ vẫn giữ trên mã/))
  })

  it('lists every attached legal name', async () => {
    renderTab()
    expect(await screen.findByText('Pháp lý đang gắn (2)')).toBeInTheDocument()
    for (const header of ['Tên pháp lý', 'Bên được dùng tên', 'Giấy tờ', 'Tình trạng']) expect(screen.getByRole('columnheader', { name: new RegExp(`^${header}`) })).toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /^Thao tác/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Thêm hồ sơ' })).not.toBeInTheDocument()
  })

  it('shows only the most urgent paper per row and opens the rest on demand without leaving the page', async () => {
    const paper = (id: number, valid_to: string | null, docState: number) => ({ id, doc_type: 1, doc_no: `SO-${id}`, valid_to, state: docState, state_label: '' })
    const record = checkResult['7'].records[0]
    state.check.mockResolvedValue({ '7': { ...checkResult['7'], records: [{ ...record, documents: [paper(1, null, 1), paper(2, '2027-03-05', 2), paper(3, '2027-03-01', 2)] }] } })
    renderTab()
    expect(await screen.findByText('SO-3')).toBeInTheDocument()
    expect(screen.queryByText('SO-1')).not.toBeInTheDocument()
    expect(screen.queryByText('SO-2')).not.toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Xem cả 3 giấy' }))
    const panel = within(await screen.findByRole('dialog'))
    expect(panel.getAllByRole('listitem').map((li) => /SO-\d/.exec(li.textContent ?? '')?.[0])).toEqual(['SO-3', 'SO-2', 'SO-1'])
    fireEvent.click(panel.getByText('SO-1'))
    expect(screen.getByRole('dialog')).toBeInTheDocument()
  })

  it('two legal names with the same name and company show their codes', async () => {
    state.names.mockResolvedValue(twoNames().map((n, i) => ({ ...n, code: `PL-${i + 1}`, lessee_names: 'CÔNG TY A' })))
    renderTab()
    expect(await screen.findByRole('link', { name: 'Mở pháp lý Tên A · CÔNG TY A · PL-2' })).toBeInTheDocument()
  })

  it('the search box narrows the table, and clearing the filter brings every row back', async () => {
    renderTab()
    await screen.findByText('CÔNG TY A')
    fireEvent.change(screen.getByLabelText('Tìm pháp lý đang gắn'), { target: { value: 'cong ty b' } })
    await waitFor(() => expect(screen.queryByText('CÔNG TY A')).not.toBeInTheDocument())
    expect(screen.getByText('CÔNG TY B')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /Xóa lọc/ }))
    expect(await screen.findByText('CÔNG TY A')).toBeInTheDocument()
  })

  it('a legal name without a record is still listed, and the record is posted to that name', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.create'])
    state.names.mockResolvedValue([...twoNames(), makeName({ id: 9, name: 'Tên trống', records: [] })])
    state.createRecord.mockResolvedValue({ id: 99 })
    renderTab()
    expect(await screen.findByText('Pháp lý đang gắn (3)')).toBeInTheDocument()
    expect(screen.getByText('Chưa có hồ sơ')).toBeInTheDocument()
    await pickRowAction(/^Thao tác pháp lý Tên trống/, 'Thêm hồ sơ')
    const dialog = within(await screen.findByRole('dialog'))
    fireEvent.click(dialog.getByRole('button', { name: 'Thêm hồ sơ' }))
    await waitFor(() => expect(state.createRecord).toHaveBeenCalledTimes(1))
    expect(state.createRecord.mock.calls[0][0]).toBe(9)
  })

  it('a failed check shows a sentence instead of a blank table', async () => {
    state.check.mockRejectedValue(new Error('mạng'))
    state.names.mockRejectedValue(new Error('mạng'))
    renderTab()
    expect(await screen.findByText('Không kiểm được, thử tải lại')).toBeInTheDocument()
  })

  it('a product the check does not return (out of scope) still lists its legal names, not a crash', async () => {
    state.check.mockResolvedValue({})
    renderTab()
    expect((await screen.findAllByText('Chưa có kết quả kiểm')).length).toBeGreaterThan(0)
  })
})
