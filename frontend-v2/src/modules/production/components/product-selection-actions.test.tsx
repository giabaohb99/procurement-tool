import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { CrudListPage, type CrudConfig, type CrudRecord } from '@/shared/crud'
import { ProductSelectionActions } from './product-selection-actions'

const state = vi.hoisted(() => ({ denied: new Set<string>(), download: vi.fn(), post: vi.fn(), remove: vi.fn(), total: 0 }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => !state.denied.has(`${e}.${a}`), canAny: () => true }),
}))
vi.mock('@/core/telemetry/track-ui-action', () => ({ trackUiAction: vi.fn() }))
vi.mock('@/core/api', () => ({
  //  Hai trang, mỗi trang hai mã: trang 1 là 1 và 2, trang 2 là 3 và 4.
  apiGet: vi.fn(async (_path: string, options: { params: { page: number; page_size: number } }) => {
    const first = options.params.page * 2 - 1
    return { items: [first, first + 1].map((id) => ({ id, name: `SP${id}` })), total: state.total || options.params.page_size + 2, page: options.params.page }
  }),
  apiPost: (...args: unknown[]) => state.post(...args),
  apiPatch: vi.fn(),
  apiDelete: (...args: unknown[]) => state.remove(...args),
  downloadFile: (...args: unknown[]) => state.download(...args),
  extractErrorMessage: () => 'lỗi',
}))

interface Row extends CrudRecord {
  id: number
  name: string
}

const CONFIG: CrudConfig<Row> = {
  entity: 'product',
  title: 'Mã',
  unitLabel: 'sản phẩm',
  apiPath: '/api/things',
  storageKey: 'test.selection',
  columns: [{ key: 'name', header: 'Tên', cell: (r) => r.name }],
  formFields: [{ name: 'name', label: 'Tên' }],
  getItemName: (r) => r.name,
  detailRoute: (id) => `/detail/${id}`,
  renderSelectionActions: (ctx) => <ProductSelectionActions ctx={ctx} />,
}

function renderPage(config: CrudConfig<Row> = CONFIG, url = '/t') {
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}><CrudListPage config={config} /></MemoryRouter>
    </QueryClientProvider>,
  )
}

const bar = () => screen.getByRole('region', { name: 'Thao tác với dòng đã chọn' })

describe('product list selection', () => {
  beforeEach(() => {
    localStorage.clear()
    state.denied.clear()
    state.total = 0
    state.post.mockReset()
    state.remove.mockReset().mockResolvedValue(null)
    state.download.mockReset().mockResolvedValue(undefined)
  })

  it('shows no checkbox on lists that do not ask for one', async () => {
    renderPage({ ...CONFIG, renderSelectionActions: undefined })
    expect(await screen.findByText('SP1')).toBeInTheDocument()
    expect(screen.queryByRole('checkbox')).toBeNull()
  })

  it('exports exactly the ticked rows, across pages, ignoring the filters', async () => {
    renderPage(CONFIG, '/t?name=abc&sort_by=name&sort_dir=desc')
    await userEvent.click(await screen.findByRole('checkbox', { name: 'Chọn SP2' }))
    await userEvent.click(screen.getByRole('button', { name: 'Trang 2' }))
    await userEvent.click(await screen.findByRole('checkbox', { name: 'Chọn SP3' }))
    expect(within(bar()).getByText('Đã chọn 2 sản phẩm')).toBeInTheDocument()
    await userEvent.click(within(bar()).getByRole('button', { name: 'Xuất Excel' }))
    await waitFor(() => expect(state.download).toHaveBeenCalled())
    expect(state.download.mock.calls[0][2]).toEqual({ ids: '2,3', sort_by: 'name', sort_dir: 'desc' })
    expect(within(bar()).getByRole('link', { name: 'In tem' })).toHaveAttribute('href', expect.stringContaining('ids=2,3'))
  })

  it('ticks the whole page and clears everything', async () => {
    renderPage()
    await screen.findByText('SP1')
    expect(screen.queryByRole('region', { name: 'Thao tác với dòng đã chọn' })).toBeNull()
    await userEvent.click(screen.getByRole('checkbox', { name: 'Chọn cả trang' }))
    expect(within(bar()).getByText('Đã chọn 2 sản phẩm')).toBeInTheDocument()
    await userEvent.click(within(bar()).getByRole('button', { name: 'Bỏ chọn' }))
    expect(screen.queryByRole('region', { name: 'Thao tác với dòng đã chọn' })).toBeNull()
    expect(screen.getByRole('checkbox', { name: 'Chọn SP1' })).not.toBeChecked()
  })

  it('keeps the checkbox at the left edge for people with a saved column layout', async () => {
    localStorage.setItem('erp.table.test.selection', JSON.stringify({ columnOrder: ['__row_id', 'name'], knownColumns: ['__row_id', 'name'] }))
    renderPage()
    await screen.findByText('SP1')
    expect(within(screen.getAllByRole('columnheader')[0]).getByRole('checkbox')).toBeInTheDocument()
  })

  it('hides export without the permission and label printing beyond 30 products', () => {
    state.denied.add('product.export')
    render(<QueryClientProvider client={new QueryClient()}><MemoryRouter><ProductSelectionActions ctx={{ listParams: {}, replace: vi.fn(), selectedIds: Array.from({ length: 31 }, (_, i) => i + 1) }} /></MemoryRouter></QueryClientProvider>)
    expect(screen.queryByRole('button', { name: 'Xuất Excel' })).toBeNull()
    expect(screen.queryByRole('link', { name: 'In tem' })).toBeNull()
    expect(screen.getByText('In tem tối đa 30 mã')).toBeInTheDocument()
  })

  it('deletes only the products without documents and keeps the blocked ones ticked', async () => {
    state.post.mockResolvedValue({ deletable: [{ id: 1, code: 'M1' }], blocked: [{ id: 2, code: 'M2', reason: '3 dòng đơn mua hàng' }] })
    renderPage()
    await screen.findByText('SP1')
    await userEvent.click(screen.getByRole('checkbox', { name: 'Chọn cả trang' }))
    await userEvent.click(within(bar()).getByRole('button', { name: 'Xóa' }))
    const dialog = await screen.findByRole('dialog', { name: 'Xóa 1 sản phẩm?' })
    expect(within(dialog).getByText('3 dòng đơn mua hàng')).toBeInTheDocument()
    expect(state.remove).not.toHaveBeenCalled()
    await userEvent.dblClick(within(dialog).getByRole('button', { name: 'Xóa 1 sản phẩm' }))
    await waitFor(() => expect(within(bar()).getByText('Đã chọn 1 sản phẩm')).toBeInTheDocument())
    expect(state.remove).toHaveBeenCalledTimes(1)
    expect(state.remove.mock.calls[0]).toEqual(['/api/products', expect.objectContaining({ params: { ids: '1' } })])
    expect(screen.getByRole('checkbox', { name: 'Chọn SP2' })).toBeChecked()
  })

  it('offers no delete button when every ticked product is in use', async () => {
    state.post.mockResolvedValue({ deletable: [], blocked: [{ id: 1, code: 'M1', reason: '1 lô hàng' }] })
    renderPage()
    await userEvent.click(await screen.findByRole('checkbox', { name: 'Chọn SP1' }))
    await userEvent.click(within(bar()).getByRole('button', { name: 'Xóa' }))
    const dialog = await screen.findByRole('dialog', { name: 'Không xóa được mã nào' })
    expect(within(dialog).queryByRole('button', { name: /^Xóa/ })).toBeNull()
  })

  it('requires picking a status and a reason before changing many products', async () => {
    state.post.mockResolvedValue({ changed: 2, unchanged: 0 })
    renderPage()
    await screen.findByText('SP1')
    await userEvent.click(screen.getByRole('checkbox', { name: 'Chọn cả trang' }))
    await userEvent.click(within(bar()).getByRole('button', { name: 'Đổi trạng thái' }))
    const dialog = await screen.findByRole('dialog')
    const submit = within(dialog).getByRole('button', { name: 'Đổi trạng thái' })
    expect(submit).toBeDisabled()
    await userEvent.click(within(dialog).getByRole('radio', { name: 'Ngưng' }))
    expect(submit).toBeDisabled()
    await userEvent.type(within(dialog).getByRole('textbox'), 'Hết bán')
    await userEvent.click(submit)
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(state.post.mock.calls[0].slice(0, 2)).toEqual(['/api/products/bulk/status', { ids: [1, 2], biz_status: 3, note: 'Hết bán' }])
  })

  it('hides status and delete without their permissions', async () => {
    state.denied.add('product.write').add('product.delete')
    renderPage()
    await userEvent.click(await screen.findByRole('checkbox', { name: 'Chọn SP1' }))
    expect(within(bar()).queryByRole('button', { name: 'Đổi trạng thái' })).toBeNull()
    expect(within(bar()).queryByRole('button', { name: 'Xóa' })).toBeNull()
  })

  it('steps back to the last page when the current page no longer exists', async () => {
    renderPage()
    await screen.findByText('SP1')
    state.total = 2
    await userEvent.click(screen.getByRole('button', { name: 'Trang 2' }))
    expect(await screen.findByText('SP1')).toBeInTheDocument()
  })
})
