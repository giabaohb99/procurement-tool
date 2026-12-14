import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { makeMatrixResult, MATRIX_ROWS, PENDING_ROW, TREE } from '../utils/warehouse-site-fixture'
import { WarehouseSiteDetailPage } from './warehouse-site-detail-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
let granted = new Set<string>()
let serverSeesValue = true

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

function routeApi() {
  apiGet.mockImplementation((url: string, config?: { params?: Record<string, unknown> }) => {
    if (url === '/api/stock/warehouse-tree') return Promise.resolve(TREE)
    if (url === '/api/stock/sites/10/matrix') {
      const subId = config?.params?.sub_id
      return Promise.resolve(
        subId ? makeMatrixResult([PENDING_ROW], serverSeesValue) : makeMatrixResult(MATRIX_ROWS, serverSeesValue),
      )
    }
    return Promise.resolve({ items: [], total: 0 })
  })
}

function matrixParams(): Record<string, unknown> | undefined {
  const calls = apiGet.mock.calls.filter(([url]) => url === '/api/stock/sites/10/matrix')
  return (calls.at(-1)?.[1] as { params?: Record<string, unknown> } | undefined)?.params
}

function renderAt(path = '/inventory/warehouses/10') {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/warehouses/:id" element={<WarehouseSiteDetailPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  serverSeesValue = true
  granted = new Set(['warehouse.read', 'warehouse.write', 'stock.read', 'stock_value.read', 'stock_doc.create'])
  routeApi()
})

describe('WarehouseSiteDetailPage (screen 2)', () => {
  it('shows the three cards and one column per sub warehouse, scrap after the on-hand column', async () => {
    renderAt()
    expect(await screen.findByRole('heading', { name: 'Thông tin chung' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Địa chỉ và liên hệ' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Kho con của kho này' })).toBeInTheDocument()
    await screen.findByText('NAP0144')
    const headers = screen.getAllByRole('columnheader').map((th) => th.textContent ?? '')
    const index = (text: string) => headers.findIndex((h) => h.startsWith(text))
    for (const name of ['Nguyên liệu', 'Bao bì', 'Thành phẩm', 'Chờ kiểm', 'Lỗi', 'Hủy']) expect(index(name)).toBeGreaterThan(-1)
    expect(index('Lỗi')).toBeLessThan(index('Tồn tại kho'))
    expect(index('Hủy')).toBeGreaterThan(index('Tồn tại kho'))
  })

  it('names the column Đang tới, keeps ĐMH đang về apart, and prints the server short_qty', async () => {
    renderAt()
    await screen.findByText('NAP0144')
    expect(screen.getByRole('columnheader', { name: /^Đang tới/ })).toBeInTheDocument()
    expect(screen.queryByText('Đang chuyển tới')).toBeNull()
    expect(screen.getByRole('columnheader', { name: /ĐMH đang về/ })).toBeInTheDocument()
    //  Tính tay ra 150; máy chủ trả 180 nên phải hiện 180.
    expect(screen.getByText('Thiếu 180')).toBeInTheDocument()
    expect(screen.getByText('Đủ')).toBeInTheDocument()
  })

  it('links the product code to the item detail screen of this site', async () => {
    renderAt()
    const link = await screen.findByRole('link', { name: 'NAP0144' })
    expect(link).toHaveAttribute('href', '/inventory/items/NAP0144?site_id=10')
  })

  it('hides the money columns and tile without stock_value.read', async () => {
    granted.delete('stock_value.read')
    renderAt()
    await screen.findByText('NAP0144')
    expect(screen.queryByRole('columnheader', { name: /Giá trị tồn/ })).toBeNull()
    expect(screen.queryByRole('columnheader', { name: /Giá bình quân/ })).toBeNull()
    expect(screen.queryByText('Giá trị tồn')).toBeNull()
  })

  it('hides the money columns when the server says the viewer cannot see value', async () => {
    serverSeesValue = false
    renderAt()
    await screen.findByText('NAP0144')
    expect(screen.queryByRole('columnheader', { name: /Giá trị tồn/ })).toBeNull()
  })

  it('shows the money columns with both keys', async () => {
    renderAt()
    await screen.findByText('NAP0144')
    expect(screen.getByRole('columnheader', { name: /Giá trị tồn/ })).toBeInTheDocument()
  })

  it('marks a sub warehouse whose ledger is not on yet', async () => {
    renderAt()
    await screen.findByRole('heading', { name: 'Kho con của kho này' })
    expect(screen.getAllByText('Chưa bật sổ').length).toBeGreaterThan(0)
  })

  it('opens one sub warehouse and sends sub_id', async () => {
    const user = renderAt()
    await screen.findByText('NAP0144')
    const segment = screen.getByRole('group', { name: 'Chọn kho con' })
    await user.click(within(segment).getByRole('button', { name: 'Chờ kiểm' }))
    await waitFor(() => expect(matrixParams()).toMatchObject({ sub_id: 14 }))
    expect(await screen.findByText('L2611')).toBeInTheDocument()
  })

  it('splits pass and fail on QC done and posts both numbers for the stock line', async () => {
    apiPost.mockResolvedValue({})
    const user = renderAt('/inventory/warehouses/10?sub=14')
    await user.click(await screen.findByRole('button', { name: 'Kiểm xong' }))
    const passed = screen.getByLabelText('Số đạt')
    expect(passed).toHaveValue('100')
    expect(screen.getByLabelText('Số không đạt')).toHaveValue('0')
    await user.clear(passed)
    await user.type(passed, '70')
    const failed = screen.getByLabelText('Số không đạt')
    await user.clear(failed)
    await user.type(failed, '30')
    await user.click(screen.getByRole('button', { name: 'Xác nhận kiểm xong' }))
    await waitFor(() =>
      expect(apiPost).toHaveBeenCalledWith('/api/stock/subs/14/qc-done', {
        product_id: 501,
        brand_id: null,
        lot_code: 'L2611',
        owner_type: 1,
        passed_qty: 70,
        failed_qty: 30,
      }),
    )
  })

  it('refuses a QC split above the pending quantity', async () => {
    const user = renderAt('/inventory/warehouses/10?sub=14')
    await user.click(await screen.findByRole('button', { name: 'Kiểm xong' }))
    await user.clear(screen.getByLabelText('Số không đạt'))
    await user.type(screen.getByLabelText('Số không đạt'), '5')
    await user.click(screen.getByRole('button', { name: 'Xác nhận kiểm xong' }))
    expect(await screen.findByRole('alert')).toHaveTextContent(/vượt số đang chờ kiểm/)
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('offers a move-out document on the defect sub warehouse, not on usable ones', async () => {
    renderAt('/inventory/warehouses/10?sub=15')
    expect(await screen.findByRole('button', { name: 'Lập phiếu chuyển ra' })).toBeInTheDocument()
  })

  it('has no QC button for someone without stock_doc.create', async () => {
    granted.delete('stock_doc.create')
    renderAt('/inventory/warehouses/10?sub=14')
    await screen.findByText('L2611')
    expect(screen.queryByRole('button', { name: 'Kiểm xong' })).toBeNull()
  })

  it('says so when the site does not exist', async () => {
    renderAt('/inventory/warehouses/999')
    expect(await screen.findByText(/Không tìm thấy kho này/)).toBeInTheDocument()
  })
})
