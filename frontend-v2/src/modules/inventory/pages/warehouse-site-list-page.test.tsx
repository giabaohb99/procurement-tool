import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { TREE } from '../utils/warehouse-site-fixture'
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

const ALL_CODES = ['KHOTONG', 'AGRI', 'CU', 'DEGOCT', 'VANCHUYEN', 'KHOCANG']

function renderAt(path = '/inventory/warehouses') {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/inventory/warehouses" element={<WarehouseSiteListPage />} />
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

  it('labels each sub warehouse and flags the one whose ledger is not on', async () => {
    renderAt()
    await screen.findByText('DEGOCT')
    const row = getRowOf('DEGOCT')
    for (const name of ['Nguyên liệu', 'Bao bì', 'Thành phẩm', 'Chờ kiểm', 'Lỗi', 'Hủy']) {
      expect(within(row).getByText(name)).toBeInTheDocument()
    }
    expect(within(row).getAllByText('Chưa bật sổ')).toHaveLength(1)
    expect(within(getRowOf('AGRI')).queryByText('Chưa bật sổ')).toBeNull()
  })

  it('gives the port warehouse its two sub warehouses and no edit button', async () => {
    renderAt()
    await screen.findByText('KHOCANG')
    const row = getRowOf('KHOCANG')
    expect(within(row).getByText('Hàng về cảng')).toBeInTheDocument()
    expect(within(row).getByText('Chờ thông quan')).toBeInTheDocument()
    expect(within(row).getByText('Hệ thống')).toBeInTheDocument()
    expect(within(row).queryByRole('button', { name: 'Sửa' })).toBeNull()
    //  Kho hệ thống không đặt mức: bày gạch, không bày 0.
    expect(within(row).getByText('-')).toBeInTheDocument()
  })

  it('keeps only sites short of minimum when the short filter is on, pinned rows stay', async () => {
    renderAt('/inventory/warehouses?short=1')
    await screen.findByText('DEGOCT')
    expect(rowCodes()).toEqual(['KHOTONG', 'DEGOCT', 'VANCHUYEN', 'KHOCANG'])
  })

  it('hides add and edit without the warehouse write rights', async () => {
    granted = new Set(['warehouse.read'])
    renderAt()
    await screen.findByText('DEGOCT')
    expect(screen.queryByRole('button', { name: /Thêm kho/ })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Sửa' })).toBeNull()
  })
})
