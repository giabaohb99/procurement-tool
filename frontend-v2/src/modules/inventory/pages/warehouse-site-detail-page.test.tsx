import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { STOCK_FEATURES } from '../config/stock-features'
import { DEFECT_ROW, makeMatrixResult, MATRIX_ROWS, makeSub, PENDING_ROW, PORT, SLIM_CT, TREE } from '../utils/warehouse-site-fixture'
import { WarehouseSiteDetailPage } from './warehouse-site-detail-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
let granted = new Set<string>()
let serverSeesValue = true
let matrixPatch: Record<string, unknown> = {}

const KEEPERS = [
  { id: 1, warehouse_id: 10, user_id: 5, user_name: 'Trần Thủ Kho', company_id: null, company_name: 'Mọi công ty', note: '' },
]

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
    if (url === '/api/stock/sites/10/keepers') return Promise.resolve(KEEPERS)
    if (url === '/api/stock/sites/10/matrix' || url === '/api/stock/sites/95/matrix') {
      const subId = config?.params?.sub_id
      const items = subId === 14 ? [PENDING_ROW] : subId ? [DEFECT_ROW] : MATRIX_ROWS
      return Promise.resolve({ ...makeMatrixResult<unknown>(items, serverSeesValue), ...matrixPatch })
    }
    return Promise.resolve({ items: [], total: 0 })
  })
}

function matrixParams(): Record<string, unknown> | undefined {
  const calls = apiGet.mock.calls.filter(([url]) => url === '/api/stock/sites/10/matrix')
  return (calls.at(-1)?.[1] as { params?: Record<string, unknown> } | undefined)?.params
}

function DocFormProbe() {
  return <p data-testid="doc-form">{useLocation().search}</p>
}

function renderAt(path = '/inventory/warehouses/10') {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/warehouses/:id" element={<WarehouseSiteDetailPage />} />
          <Route path="/inventory/docs/new" element={<DocFormProbe />} />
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
  matrixPatch = {}
  STOCK_FEATURES.qcDone = false
  granted = new Set([
    'warehouse.read',
    'warehouse.write',
    'stock.read',
    'stock_value.read',
    'stock_doc.create',
    'stock_doc.approve',
  ])
  routeApi()
})

describe('WarehouseSiteDetailPage (screen 2)', () => {
  //  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 1): bảng không còn một cột mỗi ngăn dùng được. Kho cũ còn ba ngăn dùng
  //  được (Nguyên liệu, Bao bì, Thành phẩm) gộp thành một cột Tồn; ngăn khác mỗi loại một cột; Hủy (không tính) đứng sau cột giá.
  it('shows the three cards and one column per kind of bin, the usable bins merged into Tồn', async () => {
    renderAt()
    expect(await screen.findByRole('heading', { name: 'Thông tin chung' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Địa chỉ và liên hệ' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Ngăn riêng của kho' })).toBeInTheDocument()
    await screen.findByText('NAP0144')
    const headers = screen.getAllByRole('columnheader').map((th) => th.textContent ?? '')
    const index = (text: string) => headers.findIndex((h) => h.startsWith(text))
    for (const name of ['Tồn', 'Chờ kiểm', 'Lỗi', 'Hủy']) expect(index(name)).toBeGreaterThan(-1)
    for (const name of ['Nguyên liệu', 'Bao bì', 'Thành phẩm']) expect(index(name)).toBe(-1)
    expect(index('Tồn')).toBeLessThan(index('Lỗi'))
    expect(index('Lỗi')).toBeLessThan(index('Hủy'))
    //  Tồn tại kho (gồm Lỗi) ẩn sẵn, bật lại ở menu Cột.
    expect(index('Tồn tại kho')).toBe(-1)
    expect(screen.getByRole('columnheader', { name: /^Loại mã/ })).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /^Phân loại/ })).toBeInTheDocument()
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
    expect(screen.queryByText(/Giá trị tồn tại kho/)).toBeNull()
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
    await screen.findByRole('heading', { name: 'Ngăn riêng của kho' })
    expect(screen.getAllByText('Chưa bật sổ').length).toBeGreaterThan(0)
  })

  //  bao-CR-810 rút gọn kho con: dải nút chọn kho con bỏ; bấm ô số của ngăn (bấm lại để về cả kho) hoặc tiêu đề cột.
  it('opens one bin from its tile and goes back to the whole site on a second click', async () => {
    const user = renderAt()
    await screen.findByText('NAP0144')
    const tile = document.querySelector('[data-kpi="bucket-kind-2"]')
    if (!(tile instanceof HTMLElement)) throw new Error('không thấy ô Chờ kiểm')
    expect(tile).toHaveTextContent('Chờ kiểm')
    await user.click(tile)
    await waitFor(() => expect(matrixParams()).toMatchObject({ sub_id: 14 }))
    expect(await screen.findByText('L2611')).toBeInTheDocument()
    expect(document.querySelector('[data-kpi="bucket-kind-2"]')).toHaveAttribute('aria-pressed', 'true')
    await user.click(document.querySelector('[data-kpi="bucket-kind-2"]') as HTMLElement)
    await waitFor(() => expect(matrixParams()).not.toHaveProperty('sub_id'))
  })

  it('opens one bin from its column header', async () => {
    const user = renderAt()
    await screen.findByText('NAP0144')
    const header = screen.getByRole('columnheader', { name: /^Lỗi/ })
    await user.click(within(header).getByRole('button', { name: /Lỗi/ }))
    await waitFor(() => expect(matrixParams()).toMatchObject({ sub_id: 15 }))
  })

  //  N2 (rà phần B): máy chủ chưa có đường qc-done, nút bấm ra 404. Ẩn bằng một công tắc tới khi cụm (c) lên.
  it('hides QC done while the server has no qc-done route', async () => {
    renderAt('/inventory/warehouses/10?sub=14')
    await screen.findByText('L2611')
    expect(screen.queryByRole('button', { name: 'Kiểm xong' })).toBeNull()
    expect(screen.queryByText(/Kiểm xong: bấm nút/)).toBeNull()
  })

  it('splits pass and fail on QC done and posts both numbers for the stock line, read the Vietnamese way', async () => {
    STOCK_FEATURES.qcDone = true
    apiPost.mockResolvedValue({})
    const user = renderAt('/inventory/warehouses/10?sub=14')
    await user.click(await screen.findByRole('button', { name: 'Kiểm xong' }))
    const passed = screen.getByLabelText('Số đạt')
    expect(passed).toHaveValue('100')
    expect(screen.getByLabelText('Số không đạt')).toHaveValue('')
    await user.clear(passed)
    await user.type(passed, '70,5')
    const failed = screen.getByLabelText('Số không đạt')
    await user.type(failed, '29,5')
    await user.click(screen.getByRole('button', { name: 'Xác nhận kiểm xong' }))
    await waitFor(() =>
      expect(apiPost).toHaveBeenCalledWith('/api/stock/subs/14/qc-done', {
        product_id: 501,
        brand_id: null,
        lot_code: 'L2611',
        owner_type: 1,
        passed_qty: 70.5,
        failed_qty: 29.5,
      }),
    )
  })

  it('keeps two lines of the same product apart by company and by owner, and QC done takes the clicked one (N5)', async () => {
    STOCK_FEATURES.qcDone = true
    matrixPatch = {
      items: [
        { ...PENDING_ROW, company_id: 1, qty: 100 },
        { ...PENDING_ROW, company_id: 2, qty: 40 },
        { ...PENDING_ROW, owner_type: 2, owner_id: 7, qty: 12 },
        { ...PENDING_ROW, owner_type: 2, owner_id: 8, qty: 5 },
      ],
      total: 4,
    }
    const user = renderAt('/inventory/warehouses/10?sub=14')
    const buttons = await screen.findAllByRole('button', { name: 'Kiểm xong' })
    expect(buttons).toHaveLength(4)
    await user.click(buttons[1])
    expect(screen.getByLabelText('Số đạt')).toHaveValue('40')
  })

  //  Cột Chủ hàng chỉ hiện khi bảng có dòng không phải hàng của mình; tên trống thì ô trống.
  it('shows the owner column with owner_name only when some line is not our own', async () => {
    matrixPatch = {
      items: [
        { ...PENDING_ROW, owner_name: 'Công ty DEGO' },
        { ...PENDING_ROW, owner_type: 3, owner_id: 5, owner_name: 'Gia công An Phát', qty: 12 },
        { ...PENDING_ROW, owner_type: 2, owner_id: 7, owner_name: '', qty: 5 },
      ],
      total: 3,
    }
    renderAt('/inventory/warehouses/10?sub=14')
    expect(await screen.findByRole('columnheader', { name: /^Chủ hàng/ })).toBeInTheDocument()
    expect(screen.getByText('Gia công An Phát')).toBeInTheDocument()
    expect(screen.getByText('Công ty DEGO')).toBeInTheDocument()
  })

  it('hides the owner column when every line is our own', async () => {
    renderAt('/inventory/warehouses/10?sub=14')
    await screen.findAllByText('NAP0144')
    expect(screen.queryByRole('columnheader', { name: /^Chủ hàng/ })).not.toBeInTheDocument()
  })

  //  C1 (rà phần B): ô tự đọc dấu chấm là thập phân nên 1.000 thành 1 và lọt qua kiểm.
  it('refuses a QC split above the pending quantity, reading 1.000 as one thousand', async () => {
    STOCK_FEATURES.qcDone = true
    const user = renderAt('/inventory/warehouses/10?sub=14')
    await user.click(await screen.findByRole('button', { name: 'Kiểm xong' }))
    await user.clear(screen.getByLabelText('Số đạt'))
    await user.type(screen.getByLabelText('Số đạt'), '1.000')
    await user.click(screen.getByRole('button', { name: 'Xác nhận kiểm xong' }))
    expect(await screen.findByRole('alert')).toHaveTextContent(/vượt số đang chờ kiểm/)
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('offers a move-out document on the defect sub warehouse, not on usable ones', async () => {
    renderAt('/inventory/warehouses/10?sub=15')
    expect(await screen.findByRole('button', { name: 'Lấy ra' })).toBeInTheDocument()
  })

  it.each(['stock_doc.create', 'stock_doc.approve'])('has no QC button without %s', async (key) => {
    STOCK_FEATURES.qcDone = true
    granted.delete(key)
    renderAt('/inventory/warehouses/10?sub=14')
    await screen.findByText('L2611')
    expect(screen.queryByRole('button', { name: 'Kiểm xong' })).toBeNull()
  })

  it('says so when the site does not exist', async () => {
    renderAt('/inventory/warehouses/999')
    expect(await screen.findByText(/Không tìm thấy kho này/)).toBeInTheDocument()
  })

  it('shows the item count of each sub warehouse and falls back to has_stock when the server has none', async () => {
    renderAt()
    const card = (await screen.findByRole('heading', { name: 'Ngăn riêng của kho' })).closest('[data-slot="card"]')
    if (!(card instanceof HTMLElement)) throw new Error('không thấy thẻ kho con')
    const stockOf = (name: string) => within(card).getByRole('button', { name }).closest('tr')?.lastElementChild?.textContent
    expect(within(card).getByRole('columnheader', { name: 'Số mã' })).toBeInTheDocument()
    expect(stockOf('Nguyên liệu')).toBe('40 mã')
    expect(stockOf('Bao bì')).toMatch(/^1[.,]250 mã$/)
    expect(stockOf('Hủy')).toBe('Trống')
    //  Thành phẩm không có item_count: quay về cách cũ.
    expect(stockOf('Thành phẩm')).toBe('Có hàng')
  })

  it('lists the keepers read-only and offers Gán thủ kho only with role.write (D9)', async () => {
    granted.add('role.read')
    granted.add('role.write')
    renderAt()
    const list = await screen.findByRole('list', { name: 'Thủ kho của kho này' })
    expect(within(list).getByText('Trần Thủ Kho')).toBeInTheDocument()
    //  Chỉ đọc: không có nút gỡ ngay trong danh sách.
    expect(within(list).queryByRole('button')).toBeNull()
    expect(screen.getByRole('button', { name: 'Gán thủ kho' })).toBeInTheDocument()
  })

  it('opens the old keepers panel in a dialog from Gán thủ kho, on the site id', async () => {
    granted.add('role.read')
    granted.add('role.write')
    const user = renderAt()
    await user.click(await screen.findByRole('button', { name: 'Gán thủ kho' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByRole('heading', { name: 'Thủ kho của Dego Cần Thơ' })).toBeInTheDocument()
    expect(apiGet.mock.calls.filter(([url]) => url === '/api/stock/sites/10/keepers').length).toBeGreaterThan(0)
  })

  it('shows the keepers without the assign button for role.read only', async () => {
    granted.add('role.read')
    renderAt()
    expect(await screen.findByText('Trần Thủ Kho')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Gán thủ kho' })).toBeNull()
  })

  it('does not ask for keepers without role.read', async () => {
    renderAt()
    await screen.findByRole('heading', { name: 'Thông tin chung' })
    expect(screen.queryByText('Thủ kho')).toBeNull()
    expect(apiGet.mock.calls.some(([url]) => url === '/api/stock/sites/10/keepers')).toBe(false)
  })

  it('has the Danh mục kho breadcrumb, the in-use badge, Sửa kho and Lập phiếu', async () => {
    renderAt()
    await screen.findByRole('heading', { name: 'Thông tin chung' })
    expect(screen.getByRole('link', { name: 'Danh mục kho' })).toHaveAttribute('href', '/inventory/warehouses')
    expect(screen.getAllByText('DEGOCT').length).toBeGreaterThan(0)
    expect(screen.getByText('Đang dùng')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Sửa kho' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Lập phiếu/ })).toBeInTheDocument()
  })

  it('opens a system warehouse read-only: no Sửa kho, no Lập phiếu, no keepers, no QC (D3)', async () => {
    granted.add('role.read')
    granted.add('role.write')
    renderAt(`/inventory/warehouses/${PORT.id}?sub=97`)
    expect(await screen.findByText('Kho hệ thống, chỉ xem')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Sửa kho' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Sửa kho con' })).toBeNull()
    expect(screen.queryByRole('button', { name: /Lập phiếu/ })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Gán thủ kho' })).toBeNull()
    await screen.findByText('TP1103')
    expect(screen.queryByRole('button', { name: 'Kiểm xong' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Chuyển giữa kho con' })).toBeNull()
  })

  it('has no Lập phiếu on a stopped site', async () => {
    const stopped = { ...TREE, sites: TREE.sites.map((s) => (s.id === 10 ? { ...s, is_active: false } : s)) }
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/warehouse-tree' ? stopped : makeMatrixResult(MATRIX_ROWS)),
    )
    renderAt()
    expect(await screen.findByText('Ngừng dùng')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Lập phiếu/ })).toBeNull()
    await screen.findByText('NAP0144')
    expect(screen.queryByRole('button', { name: 'Chuyển giữa kho con' })).toBeNull()
  })

  //  N6 (rà phần B): mã chỉ có ĐMH đang về ghi Tồn tại kho 0, Giá trị tồn 0, trái luật ô 0 để trống.
  it('leaves zero on-hand and zero value blank for a code that is only on its way', async () => {
    const onlyIncoming = {
      ...MATRIX_ROWS[0],
      product_code: 'CAN0029',
      by_sub: {},
      on_hand_qty: 0,
      usable_qty: 0,
      pending_qc_qty: 0,
      defect_qty: 0,
      scrap_qty: 0,
      value: 0,
      scrap_value: 0,
    }
    matrixPatch = { items: [onlyIncoming] }
    renderAt()
    const row = (await screen.findByText('CAN0029')).closest('tr')
    expect(row).not.toBeNull()
    expect(within(row as HTMLElement).queryByText('0')).toBeNull()
  })

  it('opens the move-between-subs dialog from the first usable sub (D15)', async () => {
    const user = renderAt()
    await user.click(await screen.findByRole('button', { name: 'Chuyển giữa kho con' }))
    const dialog = await screen.findByRole('dialog', { name: 'Chuyển giữa kho con' })
    expect(within(dialog).getByRole('combobox', { name: 'Kho con đi' })).toHaveTextContent('Nguyên liệu')
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith('/api/stock/balances', expect.objectContaining({ params: expect.objectContaining({ warehouse_id: 11 }) })),
    )
  })

  it('has no move-between-subs button without stock_doc.create', async () => {
    granted.delete('stock_doc.create')
    renderAt()
    await screen.findByText('NAP0144')
    expect(screen.queryByRole('button', { name: 'Chuyển giữa kho con' })).toBeNull()
  })

  it('makes Lấy ra on the defect sub open the transfer form directly, never the internal move (N4-1)', async () => {
    const user = renderAt('/inventory/warehouses/10?sub=15')
    await user.click(await screen.findByRole('button', { name: 'Lấy ra' }))
    const search = new URLSearchParams((await screen.findByTestId('doc-form')).textContent ?? '')
    expect(Object.fromEntries(search)).toEqual({ type: '3', warehouse_id: '15', company_id: '4' })
    expect(screen.queryByRole('dialog', { name: 'Chuyển giữa kho con' })).toBeNull()
    expect(apiPost).not.toHaveBeenCalled()
  })

  //  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 1): mỗi loại ngăn một ô số (đếm mã của các ngăn), rồi ba ô cũ.
  it('shows one tile per kind of bin, then shortage, arriving and value, and no ĐMH delivery tile (D5)', async () => {
    renderAt()
    await screen.findByText('NAP0144')
    const tile = (key: string) => document.querySelector(`[data-kpi="bucket-${key}"]`)?.textContent ?? ''
    //  Ba ngăn dùng được cũ: 40 + 1.250 + 1 (Thành phẩm không có item_count, có hàng thì tính 1).
    expect(tile('kind-1')).toContain('1.291 mã')
    expect(tile('kind-1')).toContain('Dùng được')
    expect(tile('kind-3')).toContain('2 mã')
    expect(tile('kind-5')).toContain('0 mã')
    expect(screen.getByText('Mã dưới mức tối thiểu')).toBeInTheDocument()
    expect(screen.getByText('Phiếu chuyển đang tới kho này')).toBeInTheDocument()
    expect(screen.getByText('Giá trị tồn tại kho (không gồm Chờ hủy)')).toBeInTheDocument()
    expect(screen.queryByText(/Lần giao ĐMH/)).toBeNull()
    expect(document.querySelectorAll('[data-kpi]')).toHaveLength(7)
  })

  it('writes Chưa có thương hiệu for a row without brand and sends brand_id 0 for that filter', async () => {
    renderAt('/inventory/warehouses/10?brand=0')
    await screen.findByText('NAP0144')
    expect(within(screen.getByText('NAP0144').closest('tr') as HTMLElement).getByText('Chưa có thương hiệu')).toBeInTheDocument()
    expect(matrixParams()).toMatchObject({ brand_id: '0' })
  })

  it('writes — for ĐMH đang về without purchase rights, never 0', async () => {
    matrixPatch = { can_see_incoming: false, items: MATRIX_ROWS.map((row) => ({ ...row, incoming_qty: null })) }
    renderAt()
    await screen.findByText('NAP0144')
    expect(screen.getByRole('columnheader', { name: /cần quyền xem ĐMH/ })).toBeInTheDocument()
    expect(screen.getAllByTitle('cần quyền xem ĐMH').length).toBeGreaterThan(0)
  })

  it('shows the not-assigned notice from the server instead of an empty-stock sentence', async () => {
    matrixPatch = { items: [], total: 0, scope_message: 'Chưa được giao kho nào' }
    renderAt()
    expect(
      await screen.findByText('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.'),
    ).toBeInTheDocument()
    expect(screen.queryByText('Kho này chưa có tồn nào.')).not.toBeInTheDocument()
  })

  it('marks a common minimum level and writes - when no level is set', async () => {
    matrixPatch = {
      items: [
        { ...MATRIX_ROWS[0], level_common: true },
        { ...MATRIX_ROWS[1], min_qty: null, short_qty: null },
      ],
    }
    renderAt()
    await screen.findByText('NAP0144')
    expect(screen.getByText('(mức chung)')).toBeInTheDocument()
    const minCell = within(screen.getByText('TP1103').closest('tr') as HTMLElement)
      .getAllByRole('cell')
      .find((cell) => cell.getAttribute('data-column-key') === 'min_qty')
    expect(minCell?.textContent).toBe('-')
    expect(screen.getByText('Chưa đặt mức')).toBeInTheDocument()
  })

  it('links the quantity of a one-bin column to the ledger of that cell, not the merged Tồn of an old site', async () => {
    renderAt()
    await screen.findByText('NAP0144')
    const link = screen.getByRole('link', { name: '100' })
    expect(link.getAttribute('href')).toMatch(/^\/inventory\/ledger/)
    //  Tồn của kho cũ là tổng ba ngăn nên không trỏ được vào một sổ.
    expect(screen.queryByRole('link', { name: '350' })).toBeNull()
  })

  it('shows date · document · reason of the last entry in the QC sub warehouse, the document opens (D6)', async () => {
    renderAt('/inventory/warehouses/10?sub=14')
    await screen.findByText('L2611')
    expect(screen.getByRole('columnheader', { name: /Vào kho con này lúc · phiếu · lý do/ })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'PNK00224' })).toHaveAttribute('href', '/inventory/docs/224')
    expect(screen.getByText('Nhập mua chờ kiểm')).toBeInTheDocument()
  })

  it('leaves the entry cell empty, hides the lot column and says Chờ xử lý in the defect sub warehouse', async () => {
    renderAt('/inventory/warehouses/10?sub=15')
    await screen.findByText('TP1103')
    const cell = within(screen.getByText('TP1103').closest('tr') as HTMLElement)
      .getAllByRole('cell')
      .find((c) => c.getAttribute('data-column-key') === 'last_in_date')
    expect(cell?.textContent).toBe('')
    expect(screen.queryByRole('columnheader', { name: 'Lô' })).toBeNull()
    expect(screen.getByText('Chờ xử lý')).toBeInTheDocument()
    expect(screen.getByText('2 mã đang có hàng')).toBeInTheDocument()
  })

  it('says the viewer cannot see stock, cards still shown', async () => {
    granted.delete('stock.read')
    renderAt()
    expect(await screen.findByRole('heading', { name: 'Thông tin chung' })).toBeInTheDocument()
    expect(screen.getByText('Bạn chưa được xem tồn kho.')).toBeInTheDocument()
  })
})

//  bao-CR-810 rút gọn kho con (bản phác 16/12 khung 1): kho đã rút gọn chỉ còn một ngăn Dùng được, cộng ngăn riêng Lỗi, Chờ hủy.
describe('WarehouseSiteDetailPage, slim site by item role (bao-CR-810 rút gọn kho con)', () => {
  const SLIM_ROW = { ...MATRIX_ROWS[0], by_sub: { '41': 350, '42': 20 }, on_hand_qty: 370, usable_qty: 350, pending_qc_qty: 0, defect_qty: 20, scrap_qty: 0, item_role: 1, group_name: 'Nắp' }
  const ROLE_SUMMARY = [
    {
      item_role: 1,
      item_role_label: 'Vật tư bao bì',
      totals: [{ unit_name: 'Cái', qty: 350 }],
      item_count: 1,
      groups: [{ item_group: 'Nắp', totals: [{ unit_name: 'Cái', qty: 350 }], item_count: 1 }],
    },
    { item_role: 0, item_role_label: 'Chưa phân loại', totals: [{ unit_name: 'kg', qty: 2 }], item_count: 1, groups: [] },
  ]

  function routeSlim(site = SLIM_CT) {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/warehouse-tree') return Promise.resolve({ ...TREE, sites: [...TREE.sites, site] })
      if (url === '/api/stock/sites/40/matrix')
        return Promise.resolve({ ...makeMatrixResult<unknown>([SLIM_ROW]), site, role_summary: ROLE_SUMMARY })
      return Promise.resolve({ items: [], total: 0 })
    })
  }
  function slimParams(): Record<string, unknown> | undefined {
    const calls = apiGet.mock.calls.filter(([url]) => url === '/api/stock/sites/40/matrix')
    return (calls.at(-1)?.[1] as { params?: Record<string, unknown> } | undefined)?.params
  }

  it('shows Tồn, Lỗi and Chờ hủy, links Tồn to the ledger of the one usable bin, and has no held tile without a held bin', async () => {
    routeSlim()
    renderAt('/inventory/warehouses/40')
    await screen.findByText('NAP0144')
    const headers = screen.getAllByRole('columnheader').map((th) => th.textContent ?? '')
    expect(headers.some((h) => h.startsWith('Tồn'))).toBe(true)
    expect(headers.some((h) => h.startsWith('Lỗi'))).toBe(true)
    expect(headers.some((h) => h.startsWith('Chờ hủy'))).toBe(true)
    expect(headers.some((h) => h.startsWith('Giữ hộ'))).toBe(false)
    expect(screen.getByRole('link', { name: '350' }).getAttribute('href')).toMatch(/^\/inventory\/ledger/)
    expect(document.querySelector('[data-kpi="bucket-kind-1"]')).toHaveTextContent('412 mã')
    expect(document.querySelector('[data-kpi="bucket-kind-4"]')).toBeNull()
    //  Thẻ ngăn riêng không liệt kê ngăn Dùng được (hàng dùng được nằm chung ở kho).
    const card = screen.getByRole('heading', { name: 'Ngăn riêng của kho' }).closest('[data-slot="card"]') as HTMLElement
    expect(within(card).queryByRole('button', { name: 'Dùng được' })).toBeNull()
    expect(within(card).getByRole('button', { name: 'Lỗi' })).toBeInTheDocument()
  })

  it('adds the Giữ hộ tile when the site has a held bin', async () => {
    routeSlim({ ...SLIM_CT, subs: [...SLIM_CT.subs, makeSub({ id: 44, code: 'DEGOCT2G', name: 'Giữ hộ', sub_kind: 4, item_count: 3 })] })
    renderAt('/inventory/warehouses/40')
    await screen.findByText('NAP0144')
    expect(document.querySelector('[data-kpi="bucket-kind-4"]')).toHaveTextContent('3 mã')
  })

  it('sends item_role 0 (unclassified) and the group from the URL', async () => {
    routeSlim()
    renderAt('/inventory/warehouses/40?role=0&group=N%E1%BA%AFp')
    await screen.findByText('NAP0144')
    expect(slimParams()).toMatchObject({ item_role: 0, item_group: 'Nắp' })
  })

  it('filters by role and group in one pick from the summary strip, and clears both on a second click', async () => {
    routeSlim()
    const user = renderAt('/inventory/warehouses/40')
    await screen.findByText('NAP0144')
    await user.click(screen.getByRole('button', { name: 'Nắp 350 cái' }))
    await waitFor(() => expect(slimParams()).toMatchObject({ item_role: 1, item_group: 'Nắp' }))
    await user.click(screen.getByRole('button', { name: /Vật tư bao bì\s*350 cái/ }))
    await waitFor(() => expect(slimParams()).toMatchObject({ item_role: 1 }))
    expect(slimParams()).not.toHaveProperty('item_group')
    await user.click(screen.getByRole('button', { name: /Vật tư bao bì\s*350 cái/ }))
    await waitFor(() => expect(slimParams()).not.toHaveProperty('item_role'))
  })
})
