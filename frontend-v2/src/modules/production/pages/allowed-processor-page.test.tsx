import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { AllowedProcessorPage } from './allowed-processor-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), list: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }) }))
vi.mock('../api/allowed-processor-api', () => ({ allowedProcessorApi: { list: (...a: unknown[]) => state.list(...a) } }))
vi.mock('../components/allowed-processor-record-sheet', () => ({ AllowedProcessorRecordSheet: ({ row }: { row: { record_id: number } }) => <div role="dialog">hồ sơ {row.record_id}</div> }))
vi.mock('../hooks/use-legal-ref-options', () => ({ useLegalProcessorOptions: () => ({ options: [{ value: '5', label: 'Nơi A' }], isError: false }) }))
vi.mock('../hooks/use-allowed-processors', async (orig) => ({
  ...(await orig<object>()),
  useAllowedLegalNameOptions: () => [{ value: '9', label: 'Tên Z', hint: 'TZ' }],
}))

const row = (id: number, patch: Record<string, unknown> = {}) => ({
  scope_id: id, processor_id: 5, processor_code: 'GC5', processor_name: 'Nơi A', legal_name_id: 10 + id, legal_name_code: `T${id}`, legal_name: `Tên ${id}`,
  record_id: id, record_no: `HS-${id}`, relation_type: 1, relation_label: 'Sở hữu', expiry_state: 1, expiry_label: 'Còn hạn', biz_status: 1, biz_status_label: 'Đang kinh doanh', note: '', ...patch,
})

function Where() {
  const { pathname, search } = useLocation()
  return <span data-testid="where">{pathname + search}</span>
}
const renderPage = (url = '/production/allowed-processors') =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}><AllowedProcessorPage /><Where /></MemoryRouter>
    </QueryClientProvider>,
  )
const lastParams = () => state.list.mock.calls[state.list.mock.calls.length - 1][0]

beforeEach(() => {
  state.perms = new Set(['bom.read', 'legal_name.read'])
  state.list.mockReset().mockResolvedValue({ total: 2, items: [row(1), row(2)] })
})

describe('AllowedProcessorPage (B12)', () => {
  it('lists the matrix grouped by processor by default and shows the processor name once per group', async () => {
    renderPage()
    expect(await screen.findByText('Tên 1')).toBeInTheDocument()
    expect(lastParams()).toMatchObject({ sort_by: 'processor_name', sort_dir: 'asc', page: 1 })
    expect(screen.getAllByText('Nơi A')).toHaveLength(1) // hai dòng cùng nơi gia công: tên chỉ hiện ở dòng đầu nhóm
  })

  it('"Tên pháp lý" view sorts by legal name on the server', async () => {
    renderPage()
    await screen.findByText('Tên 1')
    await userEvent.click(screen.getByRole('button', { name: 'Tên pháp lý' }))
    expect(screen.getByTestId('where').textContent).toContain('sort_by=legal_name')
    expect(lastParams()).toMatchObject({ sort_by: 'legal_name' })
  })

  it('without legal_name.read there is no legal-name filter, no name-type filter and no "Tên pháp lý" view', async () => {
    state.perms = new Set(['bom.read'])
    renderPage()
    await screen.findByText('Tên 1')
    expect(screen.queryByRole('combobox', { name: 'Tên pháp lý' })).toBeNull()
    expect(screen.queryByRole('combobox', { name: 'Loại tên' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Tên pháp lý' })).toBeNull()
    expect(screen.getByRole('combobox', { name: 'Quan hệ' })).toBeInTheDocument()
    // Không có quyền đọc pháp lý thì tên chỉ là chữ, không phải đường dẫn tới trang tên.
    expect(screen.queryByRole('link', { name: 'Tên 1' })).toBeNull()
  })

  it('shows the "no limit" block only when the server returns unrestricted records, with links to each record', async () => {
    state.list.mockResolvedValue({ total: 1, items: [row(1)], unrestricted_records: [{ record_id: 77, record_no: 'HS-77' }] })
    renderPage('/production/allowed-processors?legal_name=11')
    const link = await screen.findByRole('link', { name: 'Hồ sơ số HS-77' })
    expect(link).toHaveAttribute('href', '/production/legal-names/11#record-77')
    expect(lastParams()).toMatchObject({ legal_name_id: 11 })
  })

  it('has no "no limit" block for an ordinary result', async () => {
    renderPage()
    await screen.findByText('Tên 1')
    expect(screen.queryByText('Hồ sơ không giới hạn nơi làm')).toBeNull()
  })

  it('maps filters from the URL and ignores hand-typed junk', async () => {
    renderPage('/production/allowed-processors?processor=5&relation=1&status=1&name_type=2')
    await screen.findByText('Tên 1')
    expect(lastParams()).toMatchObject({ processor_id: 5, relation_type: 1, biz_status: 1, name_type: 2 })
    renderPage('/production/allowed-processors?processor=abc&relation=99&status=x&name_type=-1&sort_by=hack')
    await vi.waitFor(() => expect(state.list.mock.calls.length).toBeGreaterThan(1))
    expect(lastParams()).toEqual({ sort_by: 'processor_name', sort_dir: 'asc', page: 1, page_size: expect.any(Number) })
  })

  it('tells "no match for the filter" from "nothing yet"', async () => {
    state.list.mockResolvedValue({ total: 0, items: [] })
    const { unmount } = renderPage()
    expect(await screen.findByText('Chưa có nơi gia công nào được gắn với hồ sơ pháp lý.')).toBeInTheDocument()
    unmount()
    renderPage('/production/allowed-processors?relation=1')
    expect(await screen.findByText('Không có nơi gia công nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('typing a keyword asks the server from page 1, and clearing filters empties the box', async () => {
    renderPage('/production/allowed-processors?page=3')
    await screen.findByText('Tên 1')
    const box = screen.getByRole('textbox', { name: 'Tìm nơi gia công, tên pháp lý' })
    await userEvent.type(box, '  mekong ')
    await vi.waitFor(() => expect(lastParams()).toMatchObject({ q: 'mekong', page: 1 }))
    await userEvent.click(screen.getByRole('button', { name: /Xóa lọc/ }))
    expect(box).toHaveValue('')
    // Kiểm theo đường dẫn: trang 1 không từ khóa đã nằm trong bộ đệm nên không có lượt gọi mới.
    await vi.waitFor(() => expect(screen.getByTestId('where').textContent).toBe('/production/allowed-processors'))
  })

  it('clicking a row opens its record, but only for people who may read legal names', async () => {
    const { unmount } = renderPage()
    await userEvent.click((await screen.findAllByText('Sở hữu'))[1])
    expect(screen.getByRole('dialog')).toHaveTextContent('hồ sơ 2')
    unmount()
    state.perms = new Set(['bom.read'])
    renderPage()
    await userEvent.click((await screen.findAllByText('Sở hữu'))[1])
    expect(screen.queryByRole('dialog')).toBeNull()
  })

  it('cuts an over-long keyword from the URL instead of sending a rejected request', async () => {
    renderPage(`/production/allowed-processors?q=${'x'.repeat(150)}`)
    await screen.findByText('Tên 1')
    expect(lastParams().q).toHaveLength(100)
  })

  it('keeps every row of a legal-name view labeled with its processor', async () => {
    renderPage('/production/allowed-processors?sort_by=legal_name&sort_dir=asc')
    await screen.findByText('Tên 1')
    const table = screen.getByRole('table')
    expect(within(table).getAllByText('Nơi A')).toHaveLength(2)
  })
})

describe('AllowedProcessorPage on a phone', () => {
  const original = window.matchMedia
  beforeEach(() => {
    window.matchMedia = ((query: string) => ({ matches: true, media: query, addEventListener: () => {}, removeEventListener: () => {} })) as unknown as typeof window.matchMedia
  })
  afterEach(() => { window.matchMedia = original })

  it('prints the group name once and makes each row a link to its own record', async () => {
    renderPage()
    expect(await screen.findByRole('link', { name: /Tên 1/ })).toHaveAttribute('href', '/production/legal-names/11#record-1')
    expect(screen.getByRole('link', { name: /Tên 2/ })).toHaveAttribute('href', '/production/legal-names/12#record-2')
    expect(screen.getAllByText('Nơi A')).toHaveLength(1)
  })

  it('without legal_name.read the rows are plain text and there is no view switch', async () => {
    state.perms = new Set(['bom.read'])
    renderPage()
    expect(await screen.findByText('Tên 1')).toBeInTheDocument()
    expect(screen.queryByRole('link')).toBeNull()
    expect(screen.queryByRole('group', { name: 'Xem theo' })).toBeNull()
  })

  it('the legal-name view puts the processor in the row, and the switch asks the server to sort', async () => {
    renderPage()
    await screen.findByText('Tên 1')
    await userEvent.click(screen.getByRole('button', { name: 'Tên pháp lý' }))
    expect(lastParams()).toMatchObject({ sort_by: 'legal_name', sort_dir: 'asc' })
    expect(await screen.findAllByRole('link', { name: /Nơi A/ })).toHaveLength(2)
  })

  it('removing one filter chip keeps the others and returns to page 1', async () => {
    renderPage('/production/allowed-processors?processor=5&relation=1&page=3')
    await screen.findByText('Tên 1')
    await userEvent.click(screen.getByRole('button', { name: /Bỏ lọc Quan hệ/ }))
    expect(lastParams()).toMatchObject({ processor_id: 5, page: 1 })
    expect(lastParams().relation_type).toBeUndefined()
    // Hai ô lọc chính luôn hiện ngoài tờ Bộ lọc, giữ giá trị đang chọn.
    expect(screen.getByRole('combobox', { name: 'Nơi gia công' })).toHaveTextContent('Nơi A')
    expect(screen.getByRole('combobox', { name: 'Tên pháp lý' })).toBeInTheDocument()
  })
})
