import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useParams } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { DEGO_CT, TREE } from '../utils/warehouse-site-fixture'
import { WarehouseSiteListPage } from './warehouse-site-list-page'

const apiGet = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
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

function DetailStub() {
  const { id } = useParams()
  return <p>màn 2 #{id}</p>
}

const ALL_CODES = ['KHOTONG', 'AGRI', 'CU', 'DEGOCT', 'VANCHUYEN', 'KHOCANG']

function renderAt(path = '/inventory/warehouses') {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/warehouses" element={<WarehouseSiteListPage />} />
          <Route path="/inventory/total" element={<p>màn 3</p>} />
          <Route path="/inventory/warehouses/:id" element={<DetailStub />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

/** Mã kho theo thứ tự dòng của bảng: mỗi dòng có đúng một ô chữ bằng mã kho. */
function rowCodes(): string[] {
  return screen
    .getAllByRole('row')
    .map((row) => ALL_CODES.find((code) => within(row).queryByText(code, { exact: true })))
    .filter((code): code is string => Boolean(code))
}

function getRowOf(code: string): HTMLElement {
  const row = screen.getByText(code, { exact: true }).closest('tr')
  if (!row) throw new Error(`không thấy dòng ${code}`)
  return row
}

beforeEach(() => {
  apiGet.mockReset().mockImplementation((url: string) =>
    Promise.resolve(url === '/api/stock/warehouse-tree' ? TREE : { items: [], total: 0 }),
  )
  granted = new Set(['warehouse.read', 'warehouse.write', 'warehouse.create'])
})

describe('WarehouseSiteListPage (screen 1)', () => {
  it('pins the total warehouse first and the two system warehouses last, hiding stopped sites by default', async () => {
    renderAt()
    await screen.findByText('DEGOCT')
    expect(rowCodes()).toEqual(['KHOTONG', 'AGRI', 'DEGOCT', 'VANCHUYEN', 'KHOCANG'])
  })

  it('keeps the pinned rows when the keyword matches no site', async () => {
    renderAt('/inventory/warehouses?q=khong-co-kho-nay')
    await screen.findByText('KHOTONG')
    expect(rowCodes()).toEqual(['KHOTONG', 'VANCHUYEN', 'KHOCANG'])
  })

  it('lists a stopped site after the active ones when every status is asked for', async () => {
    renderAt('/inventory/warehouses?status=all')
    await screen.findByText('CU')
    expect(rowCodes()).toEqual(['KHOTONG', 'AGRI', 'DEGOCT', 'CU', 'VANCHUYEN', 'KHOCANG'])
    expect(within(getRowOf('CU')).getByText('Ngừng dùng')).toBeInTheDocument()
  })

  it('shows the link code as a grey line under the name, full text on hover, nothing when empty', async () => {
    const longAlias = 'Công ty TNHH Một thành viên Sản xuất Thương mại Hà Long, chi nhánh khu công nghiệp số 2'
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/warehouse-tree'
          ? { ...TREE, sites: TREE.sites.map((site) => (site.code === 'AGRI' ? { ...site, alias: `  ${longAlias} ` } : site)) }
          : { items: [], total: 0 },
      ),
    )
    renderAt()
    await screen.findByText('DEGOCT')
    expect(within(getRowOf('DEGOCT')).getByText('CT,DEGO-CT')).toHaveAttribute('title', 'CT,DEGO-CT')
    //  Tên dài cắt một dòng, rê chuột xem đủ; khoảng trắng đầu cuối bỏ.
    expect(within(getRowOf('AGRI')).getByText(longAlias)).toHaveAttribute('title', longAlias)
  })

  it('labels each own bin, hides the usable bins, and flags the one whose ledger is not on', async () => {
    renderAt()
    await screen.findByText('DEGOCT')
    const row = getRowOf('DEGOCT')
    for (const name of ['Chờ kiểm', 'Lỗi', 'Hủy']) {
      expect(within(row).getByText(name)).toBeInTheDocument()
    }
    //  bao-CR-810 rút gọn kho con: ngăn Dùng được là tồn của chính kho vật lý, không bày nhãn ở cột Ngăn.
    for (const name of ['Nguyên liệu', 'Bao bì', 'Thành phẩm']) {
      expect(within(row).queryByText(name)).toBeNull()
    }
    expect(within(row).getAllByText('Chưa bật sổ')).toHaveLength(1)
    expect(within(getRowOf('AGRI')).queryByText('Chưa bật sổ')).toBeNull()
  })

  it('gives the port warehouse its two sub warehouses', async () => {
    renderAt()
    await screen.findByText('KHOCANG')
    const row = getRowOf('KHOCANG')
    expect(within(row).getByText('Hàng về cảng')).toBeInTheDocument()
    expect(within(row).getByText('Chờ thông quan')).toBeInTheDocument()
    expect(within(row).getByText('Hệ thống')).toBeInTheDocument()
    //  Kho hệ thống không đặt mức: bày gạch, không bày 0.
    expect(within(row).getByText('-')).toBeInTheDocument()
  })

  it('keeps only sites short of minimum when the short filter is on, pinned rows stay', async () => {
    renderAt('/inventory/warehouses?short=1')
    await screen.findByText('DEGOCT')
    expect(rowCodes()).toEqual(['KHOTONG', 'DEGOCT', 'VANCHUYEN', 'KHOCANG'])
  })

  it('opens the new site dialog from Thêm kho, not the old warehouse form', async () => {
    const user = userEvent.setup()
    renderAt()
    await screen.findByText('DEGOCT')
    await user.click(screen.getByRole('button', { name: /Thêm kho/ }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByRole('heading', { name: 'Thêm kho' })).toBeInTheDocument()
    expect(within(dialog).getByLabelText('Mã kho')).toBeInTheDocument()
    //  Form cũ có ô Kho cha / Là kho tổng; hộp mới không có.
    expect(within(dialog).queryByText(/Kho cha|Là kho tổng/)).toBeNull()
  })

  it('has no action column: no Xem or Sửa button on any row (D16)', async () => {
    renderAt()
    await screen.findByText('DEGOCT')
    expect(screen.queryByRole('columnheader', { name: 'Thao tác' })).toBeNull()
    for (const code of ['KHOTONG', 'DEGOCT', 'KHOCANG']) {
      expect(within(getRowOf(code)).queryByRole('button', { name: /^(Xem|Sửa)$/ })).toBeNull()
    }
    //  Thêm kho vẫn ở màn 1.
    expect(screen.getByRole('button', { name: /Thêm kho/ })).toBeInTheDocument()
  })

  it.each([
    ['KHOTONG', 'màn 3'],
    ['DEGOCT', 'màn 2 #10'],
    ['KHOCANG', 'màn 2 #95'],
  ])('opens the right screen when the %s row is clicked', async (code, screenText) => {
    const user = userEvent.setup()
    renderAt()
    await screen.findByText(code)
    if (code === 'KHOTONG') expect(within(getRowOf(code)).getByText('Kho tổng (chỉ xem)')).toBeInTheDocument()
    if (code === 'KHOCANG') expect(within(getRowOf(code)).getByText(/chờ thông quan hoặc đã về cảng/)).toBeInTheDocument()
    await user.click(within(getRowOf(code)).getByText(code, { exact: true }))
    expect(await screen.findByText(screenText)).toBeInTheDocument()
  })

  it.each([
    ['KHOTONG', 'màn 3'],
    ['AGRI', 'màn 2 #20'],
    ['VANCHUYEN', 'màn 2 #90'],
  ])('opens the %s row with Enter after tabbing to it', async (code, screenText) => {
    const user = userEvent.setup()
    renderAt()
    await screen.findByText(code)
    const row = getRowOf(code)
    expect(row).toHaveAttribute('tabindex', '0')
    row.focus()
    expect(row).toHaveFocus()
    await user.keyboard('{Enter}')
    expect(await screen.findByText(screenText)).toBeInTheDocument()
  })

  it('does not open a row when Enter is pressed in the search box', async () => {
    const user = userEvent.setup()
    renderAt()
    await screen.findByText('DEGOCT')
    await user.type(screen.getByRole('textbox', { name: 'Tìm kho' }), 'dego{Enter}')
    expect(screen.queryByText(/^màn /)).toBeNull()
  })

  it('finds a site by the code of one of its sub warehouses', async () => {
    renderAt('/inventory/warehouses?q=degoctq')
    await screen.findByText('DEGOCT')
    expect(rowCodes()).toEqual(['KHOTONG', 'DEGOCT', 'VANCHUYEN', 'KHOCANG'])
  })

  it('leaves the item counts blank, not zero, when the server hides them', async () => {
    const hidden = { ...TREE, sites: [{ ...DEGO_CT, item_count: null, short_count: null }] }
    apiGet.mockImplementation(() => Promise.resolve(hidden))
    renderAt()
    await screen.findByText('DEGOCT')
    const cells = within(getRowOf('DEGOCT')).getAllByRole('cell')
    const stocked = cells.find((cell) => cell.getAttribute('data-column-key') === 'stocked')
    const short = cells.find((cell) => cell.getAttribute('data-column-key') === 'short')
    expect(stocked?.textContent).toBe('')
    expect(short?.textContent).toBe('')
  })

  it('says the warehouse list could not load and offers a retry', async () => {
    apiGet.mockImplementation(() => Promise.reject(new Error('mạng')))
    renderAt()
    expect(await screen.findByText('Không tải được danh mục kho.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Thử lại' })).toBeInTheDocument()
  })

  it('hides Thêm kho without warehouse.create, rows still open', async () => {
    const user = userEvent.setup()
    granted = new Set(['warehouse.read'])
    renderAt()
    await screen.findByText('DEGOCT')
    expect(screen.queryByRole('button', { name: /Thêm kho/ })).toBeNull()
    await user.click(screen.getByText('DEGOCT', { exact: true }))
    expect(await screen.findByText('màn 2 #10')).toBeInTheDocument()
  })
})
