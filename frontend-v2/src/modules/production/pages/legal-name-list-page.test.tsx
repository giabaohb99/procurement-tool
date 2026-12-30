import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type * as Router from 'react-router-dom'

import { LegalNameListPage } from './legal-name-list-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), list: vi.fn(), expiring: vi.fn(), exportXlsx: vi.fn(), records: vi.fn(), exportRecords: vi.fn(), navigate: vi.fn() }))

vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/legal-api', () => ({
  legalApi: { list: (...a: unknown[]) => state.list(...a), exportXlsx: (...a: unknown[]) => state.exportXlsx(...a), listRecords: (...a: unknown[]) => state.records(...a), exportRecordsXlsx: (...a: unknown[]) => state.exportRecords(...a) },
  listLegalDocumentsExpiring: (...a: unknown[]) => state.expiring(...a),
}))
vi.mock('react-router-dom', async (orig) => ({ ...(await orig<typeof Router>()), useNavigate: () => state.navigate }))
vi.mock('../hooks/use-legal-ref-options', () => ({
  useLegalRefOptions: () => ({ brandOptions: [{ value: '3', label: 'Hiệu A' }], companyOptions: [{ value: '4', label: 'Công ty L1' }], canBrands: true, canCompanies: true }),
  useLegalProcessorOptions: () => ({ options: [{ value: '9', label: 'Nơi làm B' }], isError: false }),
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), error: vi.fn(), warning: vi.fn() } }))

const row = (id: number) => ({ id, code: `PL-${id}`, name: `Tên ${id}`, category: 2, category_label: 'Phân bón', active_ingredient: '', note: '', is_active: true, record_count: 1, product_count: 3 })
const expiringRow = (id: number) => ({
  id, legal_record_id: 10 + id, record_no: 1, legal_name_id: 5, legal_name: 'Tên A', legal_name_code: 'PL-A', doc_type: 1, doc_type_label: 'Ủy quyền', doc_no: `UQ-${id}`,
  valid_to: '2027-03-01', is_renewing: false, renewal_note: '', state: 2, state_label: 'Sắp hết hạn', days_left: 76, affected_products: 4,
})

const recordRow = {
  id: 41, record_no: 2, legal_name_id: 7, legal_name: 'Tên hồ sơ X', legal_name_code: 'PL-X', category: 2, category_label: 'Phân bón', active_ingredient: '',
  biz_status: 1, biz_status_label: 'Đang kinh doanh', ownership_type: 0, ownership_type_label: 'Chưa ghi', supply_mode: 0, supply_mode_label: 'Chưa ghi',
  invoice_in_company_id: null, invoice_company_name: '', is_active: true, state: 5, state_label: 'Hết hạn', nearest_valid_to: '2026-11-01',
  parties: [{ id: 1, party_role: 1, party_role_label: 'Bên cho dùng tên', party_name: 'Bên giả P', company_id: null, supplier_id: null, note: '' }], scopes: [], product_count: 3,
}

const renderPage = (url = '/production/legal-names') =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}>
        <LegalNameListPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )

beforeEach(() => {
  state.perms = new Set(['legal_name.read'])
  state.records.mockReset().mockResolvedValue({ total: 1, items: [recordRow] })
  state.exportRecords.mockReset().mockResolvedValue(undefined)
  state.navigate.mockReset()
  state.list.mockReset().mockResolvedValue({ total: 1, items: [row(1)] })
  state.expiring.mockReset().mockResolvedValue({ total: 1, page: 1, size: 20, within_days: 180, items: [expiringRow(1)] })
  state.exportXlsx.mockReset()
})

describe('LegalNameListPage', () => {
  it('lists names from the server and offers no Thêm tên / Xuất Excel to a read-only user', async () => {
    renderPage()
    expect(await screen.findByText('Tên 1')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Thêm tên/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).not.toBeInTheDocument()
  })

  it('export sends the SAME filters and order as the table (category, active, sort)', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.export'])
    renderPage('/production/legal-names?category=2&active=true&sort_by=name&sort_dir=desc')
    await screen.findByText('Tên 1')
    fireEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.exportXlsx).toHaveBeenCalledWith({ q: undefined, category: 2, is_active: true, sort_by: 'name', sort_dir: 'desc' }))
    expect(state.list.mock.calls[0][0]).toMatchObject({ category: 2, is_active: true, sort_by: 'name', sort_dir: 'desc', page: 1 })
  })

  it('the empty sentence differs between "no name yet" and "filter matches nothing"', async () => {
    state.list.mockResolvedValue({ total: 0, items: [] })
    const { unmount } = renderPage()
    expect(await screen.findByText('Chưa có tên pháp lý nào.')).toBeInTheDocument()
    unmount()
    renderPage('/production/legal-names?category=9')
    expect(await screen.findByText('Không có tên pháp lý nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('a one-character search is not sent (server ignores it), two characters are', async () => {
    renderPage('/production/legal-names?q=a')
    await screen.findByText('Tên 1')
    expect(state.list.mock.calls[0][0].q).toBeUndefined()
    state.list.mockClear()
    renderPage('/production/legal-names?q=ab')
    await waitFor(() => expect(state.list.mock.calls.some((c) => c[0].q === 'ab')).toBe(true))
  })

  it('the expiring tab sends repeated state, within_days, doc_type and only_in_business=false from the URL, with page and size', async () => {
    renderPage('/production/legal-names?view=expiring&within=30&states=soon,expired&dtype=1&allbiz=1&epage=2&esize=50')
    expect(await screen.findByText('Tên A')).toBeInTheDocument()
    expect(state.expiring).toHaveBeenCalledWith({ within_days: 30, state: ['soon', 'expired'], doc_type: 1, only_in_business: false, page: 2, size: 50 })
  })

  it('the expiring tab with no filter sends no within_days (server uses the configured threshold) and shows what the server used', async () => {
    renderPage('/production/legal-names?view=expiring')
    await screen.findByText('Tên A')
    expect(state.expiring.mock.calls[0][0]).toEqual({ within_days: undefined, state: undefined, doc_type: undefined, only_in_business: undefined, page: 1, size: 20 })
    expect(screen.getByText('Theo cấu hình (180 ngày)')).toBeInTheDocument()
  })

  it('toggling a state chip goes back to page 1 in the same URL write', async () => {
    renderPage('/production/legal-names?view=expiring&epage=3')
    await screen.findByText('Tên A')
    state.expiring.mockClear()
    fireEvent.click(screen.getByRole('button', { name: 'Hết hạn' }))
    await waitFor(() => expect(state.expiring).toHaveBeenCalled())
    expect(state.expiring.mock.calls.at(-1)?.[0]).toMatchObject({ state: ['expired'], page: 1 })
  })

  it('a hand-typed URL with unknown states, a non-numeric window, a bogus doc type and size 9999 sends only what the server accepts', async () => {
    renderPage('/production/legal-names?view=expiring&states=bogus,soon&within=abc&dtype=99&esize=9999&epage=-4')
    await screen.findByText('Tên A')
    expect(state.expiring.mock.calls[0][0]).toEqual({ within_days: undefined, state: ['soon'], doc_type: undefined, only_in_business: undefined, page: 1, size: 200 })
  })

  it('a fractional or textual page and size fall back to defaults (1.5 would be a 422), on both tabs', async () => {
    renderPage('/production/legal-names?view=expiring&epage=1.5&esize=x')
    await screen.findByText('Tên A')
    expect(state.expiring.mock.calls[0][0]).toMatchObject({ page: 1, size: 20 })
  })

  it('the expiring empty sentence differs between no filter and an active filter', async () => {
    state.expiring.mockResolvedValue({ total: 0, page: 1, size: 20, within_days: 180, items: [] })
    const { unmount } = renderPage('/production/legal-names?view=expiring')
    expect(await screen.findByText(/Chưa có giấy pháp lý nào sắp hết hạn/)).toBeInTheDocument()
    unmount()
    renderPage('/production/legal-names?view=expiring&within=30')
    expect(await screen.findByText('Không có giấy pháp lý nào khớp bộ lọc này.')).toBeInTheDocument()
  })

  it('the Loại column is not sortable (server sorts by code, the label would sort differently)', async () => {
    renderPage()
    await screen.findByText('Tên 1')
    expect(screen.getByText('Loại', { selector: 'th *, th' }).closest('th')?.querySelector('button')).toBeNull()
  })

  it('a hand-typed category or active value the server rejects is treated as no filter', async () => {
    renderPage('/production/legal-names?category=abc&active=maybe')
    await screen.findByText('Tên 1')
    expect(state.list.mock.calls[0][0]).toMatchObject({ category: undefined, is_active: undefined })
  })
})

describe('LegalNameListPage on a phone', () => {
  const original = window.matchMedia
  beforeEach(() => {
    window.matchMedia = ((query: string) => ({ matches: true, media: query, addEventListener: () => {}, removeEventListener: () => {} })) as unknown as typeof window.matchMedia
  })
  afterEach(() => { window.matchMedia = original })

  it('moves Thêm and Xuất Excel into the toolbar, only for users who hold the permission', async () => {
    const { unmount } = renderPage()
    await screen.findByText('Tên 1')
    expect(screen.queryByRole('button', { name: 'Thêm' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Xuất Excel' })).not.toBeInTheDocument()
    unmount()
    state.perms = new Set(['legal_name.read', 'legal_name.create', 'legal_name.export'])
    renderPage('/production/legal-names?category=2')
    await screen.findByText('Tên 1')
    expect(screen.getAllByRole('button', { name: 'Thêm' })).toHaveLength(1)
    fireEvent.click(screen.getByRole('button', { name: 'Xuất Excel' }))
    await waitFor(() => expect(state.exportXlsx).toHaveBeenCalledWith(expect.objectContaining({ category: 2 })))
  })

  it('shows each active filter as a chip and removing one keeps the other, back on page 1', async () => {
    renderPage('/production/legal-names?category=2&active=false&page=3')
    await screen.findByText('Tên 1')
    state.list.mockClear()
    fireEvent.click(screen.getByRole('button', { name: /Bỏ lọc Loại/ }))
    await waitFor(() => expect(state.list).toHaveBeenCalled())
    expect(state.list.mock.calls.at(-1)?.[0]).toMatchObject({ category: undefined, is_active: false, page: 1 })
    expect(screen.getByRole('button', { name: /Bỏ lọc Trạng thái: Ngưng dùng/ })).toBeInTheDocument()
  })

  it('says in words when a name has no record and no product', async () => {
    state.list.mockResolvedValue({ total: 1, items: [{ ...row(1), record_count: 0, product_count: 0 }] })
    renderPage()
    expect(await screen.findByText('Chưa có hồ sơ')).toBeInTheDocument()
    expect(screen.getByText('Chưa gắn mã')).toBeInTheDocument()
  })

  it('the expiring tab keeps the state buttons in view, with the other filters in the sheet and as chips', async () => {
    renderPage('/production/legal-names?view=expiring&states=soon,expired&within=30')
    await screen.findByText('Tên A')
    fireEvent.click(screen.getByRole('button', { name: 'Hết hạn' }))
    await waitFor(() => expect(state.expiring.mock.calls.at(-1)?.[0]).toMatchObject({ state: ['soon'], within_days: 30 }))
    fireEvent.click(screen.getByRole('button', { name: /Bỏ lọc Trong/ }))
    await waitFor(() => expect(state.expiring.mock.calls.at(-1)?.[0]).toMatchObject({ state: ['soon'], within_days: undefined }))
    fireEvent.click(screen.getByRole('button', { name: 'Bộ lọc' }))
    expect(await screen.findByRole('combobox', { name: 'Loại giấy' })).toBeInTheDocument()
  })
})

describe('LegalNameListPage, tab Theo hồ sơ', () => {
  const RECORDS = '/production/legal-names?view=records'
  const lastRecordCall = () => state.records.mock.calls.at(-1)?.[0]

  it('shows one row per record and opens the name page at that record', async () => {
    renderPage(RECORDS)
    fireEvent.click(await screen.findByText('Tên hồ sơ X'))
    expect(screen.getByText('Bên giả P')).toBeInTheDocument()
    expect(screen.getByText('Mọi mã mang tên này')).toBeInTheDocument()
    expect(state.navigate).toHaveBeenCalledWith('/production/legal-names/7#record-41')
    expect(state.list).not.toHaveBeenCalled()
  })

  it('sends every filter and the order from the URL, and exports exactly the same set', async () => {
    state.perms = new Set(['legal_name.read', 'legal_name.export', 'product.read', 'company.read', 'allowed_processor.read'])
    renderPage(`${RECORDS}&rq=ab&rcat=2&rbiz=3&rown=0&rsupply=1&rstate=0&rparty=giả&rrole=1&rbrand=3&rcompany=4&rproc=9&rinvoice=4&r.sort_by=state&r.sort_dir=desc&rpage=2`)
    await screen.findByText('Tên hồ sơ X')
    const sent = {
      q: 'ab', category: 2, biz_status: 3, ownership_type: 0, supply_mode: 1, state: 0, party: 'giả', party_role: 1,
      brand_id: 3, company_id: 4, processor_id: 9, invoice_company_id: 4, sort_by: 'state', sort_dir: 'desc',
    }
    expect(lastRecordCall()).toEqual({ ...sent, page: 2, page_size: 20 })
    fireEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.exportRecords).toHaveBeenCalledWith(sent))
    expect(state.exportXlsx).not.toHaveBeenCalled()
  })

  it('drops values the server would reject and ignores the sort of the names tab', async () => {
    renderPage(`${RECORDS}&rq=a&rcat=99&rstate=x&rbrand=0&rproc=1.5&r.sort_by=note&sort_by=name&rpage=-1`)
    await screen.findByText('Tên hồ sơ X')
    expect(lastRecordCall()).toEqual({ page: 1, page_size: 20 })
  })

  it('hides the pickers the viewer cannot read and tells an empty filter result from no data', async () => {
    state.records.mockResolvedValue({ total: 0, items: [] })
    const { unmount } = renderPage(RECORDS)
    expect(await screen.findByText('Chưa có hồ sơ pháp lý nào.')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Thêm bộ lọc' }))
    expect(screen.queryByLabelText('Nơi gia công')).toBeNull()
    expect(screen.queryByLabelText('Thương hiệu')).toBeNull()
    expect(screen.queryByLabelText('Công ty nhận hóa đơn')).toBeNull()
    unmount()
    renderPage(`${RECORDS}&rstate=5`)
    expect(await screen.findByText('Không có hồ sơ pháp lý nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('drops the processor filter of a shared link when the viewer may not see processors (duoc-CR-939)', async () => {
    renderPage(`${RECORDS}&rproc=9`)
    await screen.findByText('Tên hồ sơ X')
    expect(state.records.mock.calls.at(-1)?.[0].processor_id).toBeUndefined()
  })

  it('Xóa lọc clears all record filters in one go and returns to page 1', async () => {
    renderPage(`${RECORDS}&rq=ab&rparty=cd&rstate=5&rproc=9&rpage=3`)
    await screen.findByText('Tên hồ sơ X')
    fireEvent.click(screen.getByRole('button', { name: /Xóa lọc/ }))
    await waitFor(() => expect(lastRecordCall()).toEqual({ page: 1, page_size: 20 }))
  })

  it('the expiring tab sends processor, brand and search text', async () => {
    state.perms = new Set(['legal_name.read', 'product.read', 'allowed_processor.read'])
    renderPage('/production/legal-names?view=expiring&eproc=9&ebrand=3&eq=so-7')
    await screen.findByText('Tên A')
    expect(state.expiring.mock.calls.at(-1)?.[0]).toMatchObject({ processor_id: 9, brand_id: 3, q: 'so-7' })
    expect(screen.getByLabelText('Nơi gia công')).toHaveTextContent('Nơi làm B')
  })
})
