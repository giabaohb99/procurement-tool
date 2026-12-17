import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { SubStockRow, WarehouseSite } from '../types/warehouse-site'
import { SCRAP_MISMATCH_HINT } from '../utils/scrap-selection'
import { DEGO_CT, makeMatrixResult, PENDING_ROW } from '../utils/warehouse-site-fixture'
import { SiteStockPanel } from './site-stock-panel'

const apiGet = vi.fn()
const apiPost = vi.fn()
let granted = new Set<string>()
let subRows: SubStockRow[] = []
let subTotal = 0

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))

/** Dòng tồn thường ở Bao bì: hàng của mình, công ty 4, có tồn. */
const OWN: SubStockRow = { ...PENDING_ROW, product_code: 'CHT0151', condition: 1, company_id: 4, owner_name: 'Dego Organic', qty: 4000 }
const OWN_2: SubStockRow = { ...OWN, product_id: 210, product_code: 'NHN0210', lot_id: null, lot_code: '', qty: 120 }
const OTHER_COMPANY: SubStockRow = { ...OWN, product_id: 300, product_code: 'NAP0043', company_id: 5, owner_name: 'Dego Lab' }
const HELD: SubStockRow = { ...OWN, product_id: 400, product_code: 'CHT0300', owner_type: 2, owner_id: 7, owner_name: '' }
const EMPTY: SubStockRow = { ...OWN, product_id: 500, product_code: 'NAP0028', qty: 0 }

function DocProbe() {
  return <p>Phiếu {useLocation().pathname}</p>
}

function renderPanel(path = '/inventory/warehouses/10?sub=12', site: WarehouseSite = DEGO_CT) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/warehouses/:id" element={<SiteStockPanel site={site} />} />
          <Route path="/inventory/docs/:id" element={<DocProbe />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

function rowBox(code: string): HTMLElement {
  return screen.getByRole('checkbox', { name: `Chọn dòng ${code}` })
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  granted = new Set(['stock.read', 'stock_value.read', 'stock_doc.create'])
  subRows = [OWN, OWN_2, OTHER_COMPANY, HELD, EMPTY]
  subTotal = 0
  apiGet.mockImplementation((url: string, config?: { params?: Record<string, unknown> }) => {
    if (url === `/api/stock/sites/${DEGO_CT.id}/matrix`) {
      const items = config?.params?.sub_id ? subRows : []
      return Promise.resolve({ ...makeMatrixResult<unknown>(items), total: subTotal || items.length })
    }
    return Promise.resolve({ items: [], total: 0 })
  })
})

describe('SiteStockPanel, Chuyển hủy selection (phase-02 11.2)', () => {
  it('shows the selection bar with sub warehouse and company once a line is ticked', async () => {
    const user = renderPanel()
    await screen.findByText('CHT0151')
    expect(screen.queryByRole('button', { name: 'Chuyển hủy' })).toBeNull()
    await user.click(rowBox('CHT0151'))
    await user.click(rowBox('NHN0210'))
    const bar = screen.getByRole('status')
    expect(bar).toHaveTextContent('Đã chọn 2 dòng')
    expect(bar).toHaveTextContent('Dego Cần Thơ › Bao bì · Dego Organic')
    await user.click(within(bar).getByRole('button', { name: 'Bỏ chọn' }))
    expect(screen.queryByRole('status')).toBeNull()
    expect(rowBox('CHT0151')).not.toBeChecked()
  })

  it('greys out lines of another company once a line is picked, and frees them when nothing is picked', async () => {
    const user = renderPanel()
    await screen.findByText('CHT0151')
    expect(rowBox('NAP0043')).toBeEnabled()
    await user.click(rowBox('CHT0151'))
    expect(rowBox('NAP0043')).toBeDisabled()
    expect(rowBox('NAP0043').parentElement).toHaveAttribute('title', SCRAP_MISMATCH_HINT)
    await user.click(rowBox('CHT0151'))
    expect(rowBox('NAP0043')).toBeEnabled()
  })

  it('never lets a held line or a zero-stock line be picked', async () => {
    renderPanel()
    await screen.findByText('CHT0151')
    expect(rowBox('CHT0300')).toBeDisabled()
    expect(rowBox('CHT0300').parentElement).toHaveAttribute('title', 'Hàng giữ hộ không chuyển vào Chờ hủy của mình')
    expect(rowBox('NAP0028')).toBeDisabled()
    expect(rowBox('NAP0028').parentElement).toHaveAttribute('title', 'Tồn bằng 0')
  })

  it('selects only pickable lines of one company with the page checkbox', async () => {
    const user = renderPanel()
    await screen.findByText('CHT0151')
    await user.click(screen.getByRole('checkbox', { name: 'Chọn mọi dòng chọn được của trang' }))
    expect(screen.getByRole('status')).toHaveTextContent('Đã chọn 2 dòng')
    expect(rowBox('NAP0043')).not.toBeChecked()
    expect(rowBox('CHT0300')).not.toBeChecked()
  })

  it('has no tick boxes in the scrap sub warehouse', async () => {
    renderPanel('/inventory/warehouses/10?sub=16')
    await screen.findByText('CHT0151')
    expect(screen.queryByRole('checkbox', { name: /^Chọn dòng/ })).toBeNull()
  })

  it('has no tick boxes without stock_doc.create', async () => {
    granted.delete('stock_doc.create')
    renderPanel()
    await screen.findByText('CHT0151')
    expect(screen.queryByRole('checkbox', { name: /^Chọn dòng/ })).toBeNull()
  })

  it('drops every pick when the page changes', async () => {
    subTotal = 100
    const user = renderPanel()
    await screen.findByText('CHT0151')
    await user.click(rowBox('CHT0151'))
    expect(screen.getByRole('status')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Trang sau' }))
    await waitFor(() => expect(screen.queryByRole('status')).toBeNull())
    expect(rowBox('CHT0151')).not.toBeChecked()
  })

  it('drops every pick when a filter changes', async () => {
    const user = renderPanel()
    await screen.findByText('CHT0151')
    await user.click(rowBox('CHT0151'))
    await user.click(screen.getAllByRole('checkbox', { name: 'Chỉ mã thiếu' })[0])
    await waitFor(() => expect(screen.queryByRole('status')).toBeNull())
  })

  it('drops every pick when the bin changes, even after coming back', async () => {
    const user = renderPanel()
    await screen.findByText('CHT0151')
    await user.click(rowBox('CHT0151'))
    //  DEGO_CT là kho cũ còn ba ngăn Dùng được: dải tiêu đề ngăn có nút chuyển qua lại giữa ba ngăn đó.
    await user.click(screen.getByRole('button', { name: 'Thành phẩm' }))
    await user.click(screen.getByRole('button', { name: 'Bao bì' }))
    await screen.findByText('CHT0151')
    expect(screen.queryByRole('status')).toBeNull()
    expect(rowBox('CHT0151')).not.toBeChecked()
  })

  it('greys out Chuyển hủy and says where to add one when the site has no scrap sub', async () => {
    const site = { ...DEGO_CT, subs: DEGO_CT.subs.filter((sub) => sub.sub_kind !== 5) }
    const user = renderPanel('/inventory/warehouses/10?sub=12', site)
    await screen.findByText('CHT0151')
    await user.click(rowBox('CHT0151'))
    const button = screen.getByRole('button', { name: 'Chuyển hủy' })
    expect(button).toBeDisabled()
    expect(button.parentElement).toHaveAttribute('title', 'Dego Cần Thơ chưa bật ngăn Chờ hủy; bật ở màn Danh mục kho')
  })

  it('opens the draft dialog with the picked lines and clears the picks after the draft is made', async () => {
    apiPost.mockResolvedValue({ id: 170, code: 'PC20170', doc_no: null })
    const user = renderPanel()
    await screen.findByText('CHT0151')
    await user.click(rowBox('CHT0151'))
    await user.click(screen.getByRole('button', { name: 'Chuyển hủy' }))
    const dialog = await screen.findByRole('dialog', { name: 'Lập phiếu chuyển hủy' })
    expect(within(dialog).getByLabelText('Số chuyển hủy CHT0151')).toHaveValue('4.000')
    expect(within(dialog).queryByLabelText('Số chuyển hủy NHN0210')).toBeNull()
    await user.type(within(dialog).getByLabelText(/Lý do/), 'Chai móp')
    await user.click(within(dialog).getByRole('button', { name: 'Lập phiếu' }))
    expect(await screen.findByText('Phiếu /inventory/docs/170')).toBeInTheDocument()
    expect(apiPost).toHaveBeenCalledWith(
      '/api/stock/docs/scrap-draft',
      expect.objectContaining({ company_id: 4, from_sub_id: 12, to_sub_id: 16 }),
      expect.anything(),
    )
  })
})

describe('SiteStockPanel, way out of Lỗi and Hủy (phase-02 11.6)', () => {
  it('says Lấy ra on the defect sub warehouse', async () => {
    renderPanel('/inventory/warehouses/10?sub=15')
    expect(await screen.findByRole('button', { name: 'Lấy ra' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Lập phiếu chuyển ra' })).toBeNull()
  })

  it('opens an issue form with reason Xuất hủy from the scrap sub warehouse', async () => {
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    function FormProbe() {
      return <p data-testid="doc-form">{useLocation().search}</p>
    }
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={['/inventory/warehouses/10?sub=16']}>
          <Routes>
            <Route path="/inventory/warehouses/:id" element={<SiteStockPanel site={DEGO_CT} />} />
            <Route path="/inventory/docs/new" element={<FormProbe />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    )
    const user = userEvent.setup()
    await user.click(await screen.findByRole('button', { name: 'Lập phiếu xuất hủy' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(Object.fromEntries(search)).toEqual({ type: '2', warehouse_id: '16', company_id: '4', reason_code: 'XUAT_HUY' })
  })
})
