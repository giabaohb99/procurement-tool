import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockReportMeta } from '../types/stock-report'
import type { Warehouse } from '../types/warehouse'
import { WarehouseDetailPage } from './warehouse-detail-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiDelete = vi.fn()
/** Quyền đang cấp, dạng `entity.action`; mỗi bài đặt lại trong `beforeEach`. */
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: (...args: unknown[]) => apiDelete(...args),
  downloadFile: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))
//  Dấu vết là màn con tự gọi API riêng — không phải thứ bài này chịu trách nhiệm.
vi.mock('@/shared/audit', () => ({
  AuditTimeline: () => <div>dấu vết</div>,
  AuditActivityFeed: () => <div>hoạt động</div>,
}))

const ALL_READ = [
  'warehouse.read',
  'warehouse.write',
  'stock.read',
  'stock_doc.read',
  'stock_doc.create',
  'inventory.read',
  'company.read',
  'product.read',
]

const LEDGER_WAREHOUSE: Warehouse = {
  id: 33,
  code: 'KHO-VTBB',
  name: 'Kho vật tư bao bì',
  is_active: true,
  warehouse_type: 1,
  company_id: 4,
  is_group: false,
  uses_stock_ledger: true,
  parent_id: 30,
}

const GROUP_WAREHOUSE: Warehouse = { ...LEDGER_WAREHOUSE, code: 'KHO-TONG', name: 'Kho tổng', is_group: true, uses_stock_ledger: false, parent_id: null }

const CATALOG: Warehouse[] = [
  { id: 41, code: 'KHO-CON-A', name: 'Kho con A', is_active: true, parent_id: 33 },
  { id: 42, code: 'KHO-CON-B', name: 'Kho con B', is_active: true, parent_id: 33 },
  { id: 43, code: 'KHO-LA', name: 'Kho nơi khác', is_active: true, parent_id: 30 },
]

const REPORTS: StockReportMeta[] = [
  {
    code: 'KB02',
    title: 'Sổ giao dịch',
    filters: [
      { key: 'date_from', label: 'Từ ngày', type: 'date_from', required: true, default: '2026-12-01' },
      { key: 'warehouse_id', label: 'Kho', type: 'warehouse' },
      { key: 'q', label: 'Số phiếu, chứng từ gốc', type: 'text' },
    ],
  },
]

const KEEPERS = [
  { id: 5, warehouse_id: 33, user_id: 80, user_name: 'Lê Văn Kho', company_id: null, company_name: 'Mọi công ty', note: '' },
]

function routeApi(warehouse: Warehouse) {
  apiGet.mockImplementation((url: string) => {
    if (url === `/api/warehouses/${warehouse.id}`) return Promise.resolve(warehouse)
    if (url === '/api/warehouses') return Promise.resolve({ items: CATALOG, total: CATALOG.length })
    if (url === '/api/stock/reports') return Promise.resolve({ items: REPORTS })
    if (url === '/api/stock/reports/KB02') return Promise.resolve({ code: 'KB02', columns: [], items: [], total: 0 })
    if (url === `/api/warehouses/${warehouse.id}/keepers`) return Promise.resolve(KEEPERS)
    if (url === '/api/users') return Promise.resolve({ items: [{ id: 81, full_name: 'Trần Thủ Kho', code: 'NV081' }], total: 1 })
    return Promise.resolve({ items: [], total: 0 })
  })
}

/** Đường dẫn đang đứng, để kiểm nút lập phiếu điều hướng tới đâu. */
function LocationProbe() {
  const location = useLocation()
  return <div data-testid="location">{location.pathname + location.search}</div>
}

function renderAt(path: string) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/warehouses/:id" element={<WarehouseDetailPage />} />
          <Route path="*" element={<LocationProbe />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

/** Tham số của lần gọi gần nhất tới `url`. */
function lastParams(url: string): Record<string, unknown> | undefined {
  const calls = apiGet.mock.calls.filter(([called]) => called === url)
  return (calls.at(-1)?.[1] as { params?: Record<string, unknown> } | undefined)?.params
}

async function tabNames() {
  await screen.findByRole('tab', { name: 'Thông tin' })
  return screen.getAllByRole('tab').map((tab) => tab.textContent)
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  granted = new Set(ALL_READ)
})

describe('WarehouseDetailPage tabs', () => {
  it('gives a ledger warehouse its stock, docs and ledger tabs but no child-warehouse tab', async () => {
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33')
    expect(await tabNames()).toEqual(['Thông tin', 'Tồn kho', 'Phiếu kho', 'Sổ giao dịch'])
  })

  it('gives a group warehouse its child-warehouse tab and no docs tab, since docs never sit on a group', async () => {
    routeApi(GROUP_WAREHOUSE)
    renderAt('/inventory/warehouses/33')
    expect(await tabNames()).toEqual(['Thông tin', 'Tồn kho', 'Sổ giao dịch', 'Kho con'])
  })

  it('hides each tab whose read permission is missing instead of opening it onto a 403', async () => {
    granted = new Set(['warehouse.read', 'stock.read'])
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33')
    expect(await tabNames()).toEqual(['Thông tin', 'Tồn kho', 'Sổ giao dịch'])
  })

  it('keeps the docs tab for a user who reads docs but not stock', async () => {
    granted = new Set(['warehouse.read', 'stock_doc.read'])
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33')
    expect(await tabNames()).toEqual(['Thông tin', 'Phiếu kho'])
  })

  it('shows no tab strip for a plain warehouse without ledger to a user who only reads the warehouse catalog', async () => {
    granted = new Set(['warehouse.read'])
    routeApi({ ...LEDGER_WAREHOUSE, uses_stock_ledger: false })
    renderAt('/inventory/warehouses/33')
    expect(await screen.findByText('Kho vật tư bao bì')).toBeInTheDocument()
    expect(screen.queryByRole('tab')).toBeNull()
  })
})

describe('WarehouseDetailPage stock tab', () => {
  it('locks the shared stock table on this warehouse and keeps its filters apart from other tables', async () => {
    routeApi(LEDGER_WAREHOUSE)
    //  `q` trần là của bảng khác cùng trang (hay link cũ): tab tồn chỉ đọc tham số có tiền tố của nó.
    renderAt('/inventory/warehouses/33?tab=stock&q=khac&stock.q=COC&stock.warehouse_id=99')

    await waitFor(() => expect(lastParams('/api/stock/balances')).toBeDefined())
    expect(lastParams('/api/stock/balances')).toMatchObject({ warehouse_id: 33, q: 'COC', has_stock: 1 })
    //  Kho đã cố định: không còn ô chọn kho để chọn lệch sang kho khác.
    expect(screen.queryByRole('combobox', { name: 'Kho' })).toBeNull()
    //  Đang gõ từ khóa nên câu rỗng nói *khớp bộ lọc*, không nói kho chưa có tồn.
    expect(await screen.findByText('Không có dòng tồn nào khớp bộ lọc.')).toBeInTheDocument()
  })

  it('says the warehouse itself has no stock when nothing but the fixed warehouse is applied', async () => {
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=stock')
    expect(await screen.findByText('Kho này chưa có tồn nào trên sổ kho sản xuất.')).toBeInTheDocument()
  })

  it('explains a warehouse without the ledger and links to the purchasing stock filtered on its code', async () => {
    routeApi({ ...LEDGER_WAREHOUSE, code: 'KHO A&B', uses_stock_ledger: false })
    renderAt('/inventory/warehouses/33?tab=stock')

    expect(await screen.findByText('Kho này chưa dùng sổ kho sản xuất nên chưa có tồn theo sổ kho.')).toBeInTheDocument()
    //  Mã kho có ký tự đặc biệt vẫn phải ra đúng một tham số, không vỡ đường dẫn.
    expect(screen.getByRole('link', { name: 'Tồn theo Thu mua' })).toHaveAttribute(
      'href',
      '/inventory/stock?warehouse_code=KHO+A%26B',
    )
    expect(apiGet.mock.calls.some(([url]) => url === '/api/stock/balances')).toBe(false)
  })
})

describe('WarehouseDetailPage docs tab', () => {
  it('lists only docs of this warehouse and opens a new doc prefilled with warehouse and company', async () => {
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=docs')

    await waitFor(() => expect(lastParams('/api/stock/docs')).toMatchObject({ warehouse_id: 33 }))
    expect(screen.queryByRole('combobox', { name: 'Kho' })).toBeNull()
    expect(await screen.findByText('Kho này chưa có phiếu kho nào.')).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: /Lập phiếu/ }))
    await userEvent.click(await screen.findByRole('menuitem', { name: 'Phiếu nhập' }))
    const location = await screen.findByTestId('location')
    const params = new URLSearchParams(location.textContent?.split('?')[1])
    expect(location.textContent?.startsWith('/inventory/docs/new?')).toBe(true)
    expect(params.get('warehouse_id')).toBe('33')
    expect(params.get('company_id')).toBe('4')
  })

  it('has no create button for a user who can read docs but not create them', async () => {
    granted.delete('stock_doc.create')
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=docs')
    await waitFor(() => expect(lastParams('/api/stock/docs')).toBeDefined())
    expect(screen.queryByRole('button', { name: /Lập phiếu/ })).toBeNull()
  })
})

describe('WarehouseDetailPage ledger tab', () => {
  it('sends this warehouse to the ledger report and hides the warehouse filter', async () => {
    routeApi(GROUP_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=ledger&warehouse_id=5&ledger.warehouse_id=7&ledger.q=PN')

    await waitFor(() => expect(lastParams('/api/stock/reports/KB02')).toBeDefined())
    //  Kho trên đường dẫn (trần hay có tiền tố) không thắng được kho của trang đang mở.
    expect(lastParams('/api/stock/reports/KB02')).toMatchObject({ warehouse_id: 33, q: 'PN' })
    //  Các ô lọc khác vẫn còn; riêng ô kho biến mất.
    expect(screen.getAllByLabelText('Số phiếu, chứng từ gốc').length).toBeGreaterThan(0)
    expect(screen.queryByLabelText('Kho')).toBeNull()
  })
})

describe('WarehouseDetailPage child-warehouse tab', () => {
  it('lists only the direct children of this group warehouse', async () => {
    routeApi(GROUP_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=children')

    const table = await screen.findByRole('table')
    expect(await within(table).findByText('Kho con A')).toBeInTheDocument()
    expect(within(table).getByText('Kho con B')).toBeInTheDocument()
    expect(within(table).queryByText('Kho nơi khác')).toBeNull()
  })
})

describe('WarehouseDetailPage info form', () => {
  it('groups the form into general, stock-ledger and contact sections in that order', async () => {
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33')
    await screen.findByRole('tab', { name: 'Thông tin' })
    const headings = ['Thông tin chung', 'Sổ kho sản xuất', 'Liên hệ'].map((title) => screen.getByText(title))
    for (let i = 1; i < headings.length; i += 1) {
      //  Nút sau nằm SAU nút trước trong tài liệu.
      expect(headings[i - 1].compareDocumentPosition(headings[i]) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    }
  })
})

describe('WarehouseDetailPage keeper tab (bao-CR-810)', () => {
  it('hides the keeper tab from someone without role.read', async () => {
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33')
    expect(await tabNames()).not.toContain('Thủ kho')
    expect(apiGet.mock.calls.some(([url]) => url === '/api/warehouses/33/keepers')).toBe(false)
  })

  it('lists keepers read-only for role.read without role.write', async () => {
    granted.add('role.read')
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=keepers')
    expect(await screen.findByText('Lê Văn Kho')).toBeInTheDocument()
    expect(screen.getByText('Mọi công ty')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Gán thủ kho/ })).toBeNull()
    expect(screen.queryByRole('button', { name: /Gỡ/ })).toBeNull()
  })

  it('assigns a keeper for every company with role.write, sending company_id null not 0', async () => {
    granted = new Set([...ALL_READ, 'role.read', 'role.write', 'user.read'])
    apiPost.mockResolvedValue(KEEPERS)
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=keepers')
    const assign = await screen.findByRole('button', { name: /Gán thủ kho/ })
    expect(assign).toBeDisabled()
    await userEvent.click(screen.getByRole('combobox', { name: 'Tài khoản thủ kho' }))
    await userEvent.click(await screen.findByText('Trần Thủ Kho'))
    await userEvent.click(assign)
    await waitFor(() =>
      expect(apiPost).toHaveBeenCalledWith('/api/warehouses/33/keepers', { user_id: 81, company_id: null, note: '' }),
    )
  })

  it('removes a keeper after confirming, with a single request even when the confirm button is hit twice', async () => {
    granted = new Set([...ALL_READ, 'role.read', 'role.write'])
    let settle: (rows: unknown) => void = () => {}
    apiDelete.mockReset()
    apiDelete.mockImplementation(() => new Promise((resolve) => (settle = resolve)))
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33?tab=keepers')
    await userEvent.click(await screen.findByRole('button', { name: 'Gỡ Lê Văn Kho khỏi kho' }))
    const dialog = await screen.findByRole('alertdialog')
    const confirm = within(dialog).getByRole('button', { name: 'Gỡ' })
    //  Bấm đúp trước khi máy chủ trả lời: lần thứ hai không được gửi request nữa.
    fireEvent.click(confirm)
    fireEvent.click(confirm)
    await waitFor(() => expect(apiDelete).toHaveBeenCalledTimes(1))
    expect(apiDelete).toHaveBeenCalledWith('/api/warehouses/33/keepers/5')
    settle([])
    await waitFor(() => expect(screen.queryByText('Lê Văn Kho')).toBeNull())
  })
})

describe('WarehouseDetailPage defect and alias fields (bao-CR-810)', () => {
  it('shows the defect switch and the alias box in the stock-ledger section', async () => {
    routeApi(LEDGER_WAREHOUSE)
    renderAt('/inventory/warehouses/33')
    await screen.findByRole('tab', { name: 'Thông tin' })
    expect(screen.getByText('Là kho lỗi')).toBeInTheDocument()
    expect(screen.getByText('Mã liên kết')).toBeInTheDocument()
  })
})
