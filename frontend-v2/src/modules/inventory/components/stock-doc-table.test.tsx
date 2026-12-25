import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { StockDocTable } from './stock-doc-table'

/** D16 (05 bản 0.6): màn Phiếu kho không có cột Thao tác; bấm dòng mở phiếu, xóa phiếu nháp làm trong màn chi tiết. */

const apiGet = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  downloadFile: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
let denied = new Set<string>()
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => !denied.has(`${entity}.${action}`), canAccess: () => true }),
}))

const DRAFT = {
  id: 57,
  code: 'TMP00057',
  doc_no: null,
  doc_type: 1,
  doc_type_label: 'Nhập kho',
  status: 0,
  status_label: 'Nháp',
  doc_date: '2026-12-14',
  reason_id: null,
  company_id: null,
  warehouse_id: 1,
  warehouse_name: 'Dego CT',
  to_warehouse_id: null,
  partner_id: null,
  reverses_doc_id: null,
  source_code: '',
  invoice_no: '',
  ext_order_code: '',
  sales_order_code: '',
  is_auto: false,
}

function LocationProbe() {
  const location = useLocation()
  return <div data-testid="location">{location.pathname}</div>
}

function renderTable(path = '/inventory/docs') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route
            path="*"
            element={
              <>
                <StockDocTable />
                <LocationProbe />
              </>
            }
          />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  denied = new Set()
  apiGet.mockReset()
  apiGet.mockImplementation((url: string) =>
    Promise.resolve(url === '/api/stock/docs' ? { items: [DRAFT], total: 1 } : { items: [], total: 0 }),
  )
})

describe('Stock doc list (screen 5), D16', () => {
  it('has no action column and no delete button on a draft row, even with delete permission', async () => {
    renderTable()
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: 'Thao tác' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xóa phiếu nháp/ })).not.toBeInTheDocument()
  })

  it('shows the physical site with the sub in the Kho column, while the filter lists physical sites only (LOC-KHO)', async () => {
    const user = userEvent.setup()
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs')
        return Promise.resolve({
          items: [
            {
              ...DRAFT,
              id: 58,
              doc_type: 3,
              warehouse_name: 'Bao bì',
              warehouse_site_name: 'Dego Cần Thơ',
              to_warehouse_id: 2,
              to_warehouse_name: 'Thành phẩm',
              to_warehouse_site_name: 'Dego Cần Thơ',
            },
          ],
          total: 1,
        })
      if (url === '/api/warehouses')
        return Promise.resolve({
          items: [
            { id: 7, code: 'AGAMA', name: 'Agama', level: 1, parent_name: 'Kho tổng', uses_stock_ledger: true, is_active: true },
            { id: 8, code: 'AGAMAD', name: 'Hàng DEGO', level: 2, parent_id: 7, parent_name: 'Agama', uses_stock_ledger: true, is_active: true },
          ],
          total: 2,
        })
      return Promise.resolve({ items: [], total: 0 })
    })
    renderTable()
    expect(await screen.findByText('Dego Cần Thơ › Bao bì')).toBeInTheDocument()
    expect(screen.getByText('sang Thành phẩm', { exact: false })).toBeInTheDocument()
    await user.click(screen.getByRole('combobox', { name: 'Kho' }))
    const agama = await screen.findByRole('button', { name: /^Agama/ })
    expect(screen.queryByText('Agama › Hàng DEGO')).not.toBeInTheDocument()
    await user.click(agama)
    await waitFor(() => expect(lastDocParams()).toMatchObject({ warehouse_id: 7 }))
  })

  it('shows Tổng tiền only to someone with stock_value.read (D18)', async () => {
    const { unmount } = renderTable()
    expect(await screen.findByRole('columnheader', { name: /Tổng tiền/ })).toBeInTheDocument()
    unmount()
    denied = new Set(['stock_value.read'])
    renderTable()
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /Tổng tiền/ })).not.toBeInTheDocument()
  })

  it('opens the doc when the row is clicked', async () => {
    const user = userEvent.setup()
    renderTable()
    await user.click(await screen.findByText('Dego CT'))
    expect(screen.getByTestId('location')).toHaveTextContent('/inventory/docs/57')
  })
})

/** Tham số của lần gọi danh sách phiếu gần nhất. */
function lastDocParams(): Record<string, unknown> {
  const calls = apiGet.mock.calls.filter(([url]) => url === '/api/stock/docs')
  return (calls.at(-1)?.[1] as { params: Record<string, unknown> }).params
}

describe('Stock doc list (screen 5), not-assigned notice (scope_message)', () => {
  it('shows the server notice instead of the empty-list sentence', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/docs'
          ? { items: [], total: 0, scope_message: 'Chưa được giao kho nào' }
          : { items: [], total: 0 },
      ),
    )
    renderTable()
    expect(await screen.findByText('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.')).toBeInTheDocument()
    expect(screen.queryByText('Chưa có phiếu kho nào.')).not.toBeInTheDocument()
  })
})

describe('Stock doc list (screen 5), transfer kinds (D15)', () => {
  it('labels a transfer into Lỗi / Hủy under its doc type', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/docs'
          ? {
              items: [{ ...DRAFT, id: 60, doc_type: 3, doc_type_label: 'Chuyển kho', transfer_kind: 2, transfer_kind_label: 'Chuyển lỗi / hủy' }],
              total: 1,
            }
          : { items: [], total: 0 },
      ),
    )
    renderTable()
    expect(await screen.findByText('Chuyển lỗi / hủy')).toBeInTheDocument()
    expect(screen.getByText('Chuyển kho')).toBeInTheDocument()
  })

  //  Demo dev 21/12 (N9): chuyến xong có hao hụt không được ghi *Đã nhận đủ* ở danh sách.
  it('says Đã nhận xong with the loss for a finished trip that lost goods', async () => {
    const trip = { ...DRAFT, doc_type: 3, doc_type_label: 'Chuyển kho', transfer_kind: 3, status: 2, status_label: 'Đã xác nhận', transit_state: 2, transit_days: 3 }
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/docs'
          ? { items: [{ ...trip, id: 61, transit_lost_qty: '20.000' }, { ...trip, id: 62, transit_lost_qty: '0' }], total: 2 }
          : { items: [], total: 0 },
      ),
    )
    renderTable()
    const badge = await screen.findByText('Đã nhận xong (hao hụt 20)')
    //  Soát dev 22/12: nhãn 164px bị cắt trong cột 150px. Cột phải đủ chỗ, và nhãn dài hơn thì xuống dòng chứ không cắt chữ.
    expect(badge).toHaveClass('whitespace-normal', 'max-w-full')
    expect(badge).not.toHaveClass('whitespace-nowrap')
    const cell = badge.closest('td')!
    const header = screen.getByRole('columnheader', { name: /Trạng thái/ }) as HTMLTableCellElement
    expect(header.cellIndex).toBe(cell.cellIndex)
    expect(parseInt(header.style.width || cell.style.width, 10)).toBeGreaterThanOrEqual(164 + 24)
    expect(screen.getAllByText('Đã nhận đủ')).toHaveLength(1)
  })

  it('offers the kind filter only for transfers, and sends nothing by default so the server hides internal moves', async () => {
    const { unmount } = renderTable()
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Kiểu chuyển' })).not.toBeInTheDocument()
    expect(lastDocParams()).not.toHaveProperty('transfer_kind')
    unmount()

    renderTable('/inventory/docs?doc_type=3')
    expect(await screen.findByRole('combobox', { name: 'Kiểu chuyển' })).toBeInTheDocument()
    await waitFor(() => expect(lastDocParams()).toMatchObject({ doc_type: 3 }))
    expect(lastDocParams()).not.toHaveProperty('transfer_kind')
  })

  it('shows internal moves when that kind is picked', async () => {
    const user = userEvent.setup()
    renderTable('/inventory/docs?doc_type=3')
    await user.click(await screen.findByRole('combobox', { name: 'Kiểu chuyển' }))
    await user.click(await screen.findByRole('option', { name: 'Ghi nhận nội bộ' }))
    await waitFor(() => expect(lastDocParams()).toMatchObject({ doc_type: 3, transfer_kind: 1 }))
  })

  it('ignores a leftover transfer_kind in the URL when the doc type is not transfer', async () => {
    renderTable('/inventory/docs?doc_type=1&transfer_kind=1')
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(lastDocParams()).not.toHaveProperty('transfer_kind')
  })
})

describe('Stock doc list (screen 5), in-transit card and destination filter (phase-02 mục 3.4, 6)', () => {
  const SITES = [
    { id: 10, code: 'DEGOCT', name: 'DEGOCT', is_active: true, level: 1, warehouse_type: 1 },
    { id: 20, code: 'AGRI', name: 'AGRI', is_active: true, level: 1, warehouse_type: 1 },
    { id: 90, code: 'DVC', name: 'Đang vận chuyển', is_active: true, level: 1, warehouse_type: 4 },
  ]

  beforeEach(() => {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs') return Promise.resolve({ items: [DRAFT], total: 1, counts: { in_transit: 3 } })
      if (url === '/api/warehouses') return Promise.resolve({ items: SITES, total: SITES.length })
      return Promise.resolve({ items: [], total: 0 })
    })
  })

  it('shows the in-transit count on the card and toggles the trip filter', async () => {
    const user = userEvent.setup()
    renderTable()
    const card = await screen.findByRole('button', { name: 'Đang vận chuyển (3)' })
    expect(card).toHaveAttribute('aria-pressed', 'false')
    await user.click(card)
    await waitFor(() => expect(lastDocParams()).toMatchObject({ transit_state: 1 }))
    expect(lastDocParams()).not.toHaveProperty('status__in')
    await user.click(screen.getByRole('button', { name: 'Đang vận chuyển (3)' }))
    await waitFor(() => expect(lastDocParams()).not.toHaveProperty('transit_state'))
  })

  it('shows no number while the server has not counted yet', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(url === '/api/stock/docs' ? { items: [DRAFT], total: 1, counts: { in_transit: null } } : { items: [], total: 0 }),
    )
    renderTable()
    expect(await screen.findByRole('button', { name: 'Đang vận chuyển' })).toBeInTheDocument()
  })

  it('filters trips by destination site, listing ordinary sites only', async () => {
    const user = userEvent.setup()
    renderTable('/inventory/docs?status=transit')
    await user.click(await screen.findByRole('combobox', { name: 'Kho đến' }))
    const agri = await screen.findByRole('button', { name: /^AGRI/ })
    //  *Đang vận chuyển* cũng là tên nút thẻ trên thanh công cụ, nên chỉ tìm trong danh sách đang mở.
    expect(within(screen.getByRole('dialog')).queryByText('Đang vận chuyển')).not.toBeInTheDocument()
    await user.click(agri)
    await waitFor(() => expect(lastDocParams()).toMatchObject({ transit_state: 1, dest_site_id: 20 }))
  })

  it('ignores a leftover destination in the URL outside transfers and trips', async () => {
    renderTable('/inventory/docs?dest_site_id=20')
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Kho đến' })).not.toBeInTheDocument()
    expect(lastDocParams()).not.toHaveProperty('dest_site_id')
  })
})

describe('Stock doc list (screen 5), review column (phase-02 mục 12.5)', () => {
  const POSTED = { ...DRAFT, id: 70, doc_no: 'PN00070', status: 2, status_label: 'Đã xác nhận', warehouse_name: 'Kho A' }
  const OTHER = { ...DRAFT, id: 71, doc_no: 'PN00071', status: 2, status_label: 'Đã xác nhận', warehouse_name: 'Kho B' }
  const NEW_DRAFT = { ...DRAFT, id: 72, status: 1, warehouse_name: 'Kho C' }

  function stepsCalls() {
    return apiGet.mock.calls.filter(([url]) => url === '/api/approvals/steps')
  }

  it('asks the approval engine once for the whole page, skipping drafts, and shows the server summary', async () => {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs') return Promise.resolve({ items: [POSTED, OTHER, NEW_DRAFT], total: 3 })
      if (url === '/api/approvals/steps')
        return Promise.resolve({ '70': { instance_id: 9, status: 1, status_label: 'Đang duyệt', summary: 'Chờ Kế toán kho', steps: [] } })
      return Promise.resolve({ items: [], total: 0 })
    })
    renderTable()
    expect(await screen.findByText('Chờ Kế toán kho')).toBeInTheDocument()
    expect(screen.getByRole('columnheader', { name: /Kiểm duyệt/ })).toBeInTheDocument()
    expect(stepsCalls()).toHaveLength(1)
    expect(stepsCalls()[0][1]).toEqual({ params: { entity: 'stock_doc', ids: '70,71' } })
  })

  it('does not call the approval engine for a page of drafts only, and an empty server answer leaves the cells blank', async () => {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs') return Promise.resolve({ items: [NEW_DRAFT], total: 1 })
      return Promise.resolve({})
    })
    renderTable()
    expect(await screen.findByText('Kho C')).toBeInTheDocument()
    expect(stepsCalls()).toHaveLength(0)
  })

  it('falls back to the status label when the summary is empty', async () => {
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs') return Promise.resolve({ items: [POSTED], total: 1 })
      if (url === '/api/approvals/steps')
        return Promise.resolve({ '70': { instance_id: 9, status: 5, status_label: 'Đã rút', summary: '', steps: [] } })
      return Promise.resolve({ items: [], total: 0 })
    })
    renderTable()
    await waitFor(() => expect(screen.getByText('Đã rút')).toBeInTheDocument())
  })
})

describe('Stock doc list, lọc Chưa có số hóa đơn (đối chiếu vòng 2 mục B5)', () => {
  it('sends no_invoice=1 when pressed, keeps the other filters, and drops it when pressed again', async () => {
    const user = userEvent.setup()
    renderTable()
    const [toggle] = await screen.findAllByRole('button', { name: 'Chưa có số hóa đơn' })
    expect(toggle).toHaveAttribute('aria-pressed', 'false')
    expect(lastDocParams()).not.toHaveProperty('no_invoice')
    await user.click(toggle)
    await waitFor(() => expect(lastDocParams()).toMatchObject({ no_invoice: 1, status__in: '1,2' }))
    await user.click(screen.getAllByRole('button', { name: 'Chưa có số hóa đơn' })[0])
    await waitFor(() => expect(lastDocParams()).not.toHaveProperty('no_invoice'))
  })

  it('reads the filter from the URL and says no doc matches when the page is empty', async () => {
    apiGet.mockImplementation(() => Promise.resolve({ items: [], total: 0 }))
    renderTable('/inventory/docs?no_invoice=1')
    expect(await screen.findByText('Không có phiếu kho nào khớp bộ lọc.')).toBeInTheDocument()
    expect(lastDocParams()).toMatchObject({ no_invoice: 1 })
    expect(screen.getAllByRole('button', { name: 'Chưa có số hóa đơn' })[0]).toHaveAttribute('aria-pressed', 'true')
  })
})
