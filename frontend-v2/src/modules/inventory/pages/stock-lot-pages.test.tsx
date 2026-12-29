import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const perms = vi.hoisted(() => ({ write: true }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => (action === 'write' ? perms.write : entity !== 'supplier'),
    canAccess: () => true,
  }),
}))
vi.mock('../hooks/use-stock-catalog', () => ({
  useStockWarehouses: () => ({ data: { items: [] } }),
  useStockCompanies: () => ({ data: { items: [] } }),
  useSupplierSearch: () => ({ data: undefined }),
  useSupplierById: () => ({ data: undefined }),
}))
vi.mock('../hooks/use-stock-reports', () => ({
  useStockReports: () => ({
    data: { items: [{ code: 'KB05', filters: [{ key: 'warehouse_id', label: 'Kho', type: 'warehouse' }] }] },
  }),
}))
const serials = vi.hoisted(() => ({ calls: [] as unknown[] }))
vi.mock('../hooks/use-stock-serials', () => ({
  useStockSerials: (params: { lot_id?: number }) => {
    serials.calls.push(params)
    return { data: { items: [], total: params.lot_id === 9 ? 3 : 0 }, isLoading: false, isError: false }
  },
  useStockSerialHistory: () => ({ data: undefined }),
}))
vi.mock('../components/stock-lot-dialog', () => ({
  StockLotDialog: ({ lotId, showPageLink }: { lotId: number | null; showPageLink?: boolean }) =>
    lotId ? <div role="dialog">{`hộp lô ${lotId}${showPageLink === false ? ' trên trang lô' : ''}`}</div> : null,
}))
vi.mock('@/shared/audit', () => ({
  AuditTimeline: (props: { entity: string; entityId: number }) => <div>{`nhật ký ${props.entity} ${props.entityId}`}</div>,
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { LOT_LIST_SOURCE } from '../api/stock-lot-list-api'
import { StockLotDetailPage } from './stock-lot-detail-page'
import { StockLotListPage } from './stock-lot-list-page'

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: appRoutes.inventory.stockLots, element: <StockLotListPage /> },
      { path: `${appRoutes.inventory.stockLots}/:id`, element: <StockLotDetailPage /> },
      { path: '*', element: <p>trang khác</p> },
    ],
    { initialEntries: [url] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, user: userEvent.setup() }
}

/** Tiêu đề cột (bấm nhãn để sắp xếp) theo chữ đúng của nhãn. */
const header = (label: string) =>
  within(screen.getAllByRole('columnheader').find((cell) => within(cell).queryByText(label, { exact: true }))!).getByText(label, {
    exact: true,
  })

const tile = (id: string) => document.querySelector(`[data-kpi="${id}"]`) as HTMLElement

//  Màn đã nối máy chủ; bài này chạy trên dữ liệu mẫu.
LOT_LIST_SOURCE.current = 'mock'

beforeEach(() => {
  perms.write = true
  serials.calls = []
  localStorage.clear()
})

describe('Màn Lô hàng (plan 261229 mục 3.1, dữ liệu mẫu)', () => {
  it('mỗi lô một dòng, lô hết hàng ẩn; bốn ô số đếm đúng; lô ở hai kho ghi 2 kho', async () => {
    openPage(appRoutes.inventory.stockLots)
    await screen.findByText('DEMO-L01')
    expect(screen.queryByText('DEMO-L06')).not.toBeInTheDocument()
    expect(within(tile('in_stock')).getByText('8')).toBeInTheDocument()
    expect(within(tile('expiring')).getByText('2')).toBeInTheDocument()
    expect(within(tile('expired')).getByText('1')).toBeInTheDocument()
    expect(within(tile('unusable')).getByText('1')).toBeInTheDocument()
    const twoSites = screen.getByText('2 kho')
    expect(twoSites).toHaveAttribute('title', expect.stringContaining('Kho DEMO Hồ Chí Minh: 80 Cái'))
    //  Hạn gần nhất trước: lô đã hết hạn đứng đầu, lô chưa ghi hạn ở cuối.
    const lotCells = screen.getAllByText(/^DEMO-(L|S)\d+$/).map((cell) => cell.textContent)
    expect(lotCells[0]).toBe('DEMO-L03')
    expect(lotCells.slice(-2)).toEqual(['DEMO-L04', 'DEMO-S01'])
    //  Lô chưa ghi hạn ghi chữ, không để trống (L-1).
    expect(within(screen.getByText('DEMO-L04').closest('tr')!).getByText('Chưa ghi hạn')).toBeInTheDocument()
  })

  it('bấm ô Đã hết hạn thì chỉ còn lô hết hạn, bấm lại thì bỏ lọc', async () => {
    const { user, router } = openPage(appRoutes.inventory.stockLots)
    await screen.findByText('DEMO-L01')
    await user.click(tile('expired'))
    await waitFor(() => expect(screen.queryByText('DEMO-L01')).not.toBeInTheDocument())
    expect(screen.getByText('DEMO-L03')).toBeInTheDocument()
    expect(router.state.location.search).toBe('?state=expired')
    expect(tile('expired')).toHaveAttribute('aria-pressed', 'true')
    await user.click(tile('expired'))
    expect(await screen.findByText('DEMO-L01')).toBeInTheDocument()
  })

  it('tick Gồm lô đã hết hàng thì hiện lô hết hàng với tình trạng Hết hàng', async () => {
    const { user } = openPage(appRoutes.inventory.stockLots)
    await screen.findByText('DEMO-L01')
    await user.click(screen.getByRole('checkbox', { name: 'Gồm lô đã hết hàng' }))
    const row = (await screen.findByText('DEMO-L06')).closest('tr')!
    expect(within(row).getByText('Hết hàng')).toBeInTheDocument()
  })

  it('bấm dòng mở trang lô; nút Xem và xuất ở KB05 giữ bộ lọc kho', async () => {
    const { user, router } = openPage(`${appRoutes.inventory.stockLots}?site_id=5`)
    await screen.findByText('DEMO-L01')
    expect(screen.getByRole('link', { name: /Xem và xuất ở KB05/ })).toHaveAttribute('href', '/inventory/reports/KB05?warehouse_id=5')
    //  Chọn kho Cần Thơ: lô chỉ nằm ở Hồ Chí Minh không có trong danh sách.
    expect(screen.queryByText('DEMO-L03')).not.toBeInTheDocument()
    await user.click(screen.getByText('DEMO-L01'))
    await waitFor(() => expect(router.state.location.pathname).toBe(appRoutes.inventory.stockLot(1)))
  })
})

describe('Lọc theo mã từ trang mã hàng (rà Agent 4)', () => {
  it('có chip Mã kèm nút bỏ; bỏ thì về mọi mã', async () => {
    const { user, router } = openPage(`${appRoutes.inventory.stockLots}?product_id=5`)
    expect(await screen.findByText('DEMO-L01')).toBeInTheDocument()
    expect(screen.queryByText('DEMO-L03')).not.toBeInTheDocument()
    const chip = screen.getByRole('button', { name: 'Bỏ lọc theo mã hàng' })
    expect(chip).toHaveTextContent('Mã: DEMO-NAP01')
    await user.click(chip)
    await waitFor(() => expect(router.state.location.search).toBe(''))
    expect(await screen.findByText('DEMO-L03')).toBeInTheDocument()
  })
})

describe('Sắp xếp và lọc ngày ở danh sách lô (plan 0.3 mục 5.2, 5.3)', () => {
  it('bấm tiêu đề Tồn xếp tồn nhiều trước, ghi trên đường dẫn; lọc Hạn dùng từ đường dẫn', async () => {
    const { user, router } = openPage(appRoutes.inventory.stockLots)
    await screen.findByText('DEMO-L01')
    await user.click(header('Tồn'))
    await waitFor(() => expect(router.state.location.search).toContain('sort_by=qty'))
    await waitFor(() => expect(screen.getAllByText(/^DEMO-(L|S)\d+$/)[0]).toHaveTextContent('DEMO-L01'))
  })

  it('khoảng Hạn dùng trên đường dẫn bỏ lô chưa ghi hạn và lô ngoài khoảng', async () => {
    openPage(`${appRoutes.inventory.stockLots}?exp_from=2000-01-01&exp_to=2999-12-31`)
    await screen.findByText('DEMO-L01')
    expect(screen.queryByText('DEMO-L04')).not.toBeInTheDocument()
    expect(screen.queryByText('DEMO-S01')).not.toBeInTheDocument()
  })
})

describe('Trang một lô (plan 261229 mục 3.2, dữ liệu mẫu)', () => {
  it('năm thẻ xếp dọc; Đang ở đâu có dòng Tổng; lô không seri thì không có thẻ seri', async () => {
    openPage(appRoutes.inventory.stockLot(2))
    expect(await screen.findByText('Lô DEMO-L02')).toBeInTheDocument()
    for (const title of ['Thông tin lô', 'Đang ở đâu', 'Phiếu kho của lô']) {
      expect(screen.getByText(title)).toBeInTheDocument()
    }
    expect(screen.queryByText('Số seri của lô')).not.toBeInTheDocument()
    expect(screen.getByText('nhật ký stock_lot 2')).toBeInTheDocument()
    const total = screen.getByText('Tổng tồn của lô').closest('tr')!
    //  Dòng ngăn Chờ hủy liệt kê nhưng không cộng vào Tổng (mục 9 điểm 2).
    expect(within(total).getByText('200')).toBeInTheDocument()
    expect(within(total).getByText('không gồm Chờ hủy, Giữ hộ')).toBeInTheDocument()
    //  Nền dòng Tổng khai cả odd / even / hover nên sọc của bảng không đè, dù dòng Tổng rơi vào hàng chẵn hay lẻ.
    const tokens = total.className.split(' ')
    for (const token of ['odd:bg-sky-50', 'even:bg-sky-50', 'hover:bg-sky-50']) expect(tokens).toContain(token)
    for (const variant of ['dark:odd:', 'dark:even:', 'dark:hover:']) {
      expect(tokens.some((token) => token.startsWith(`${variant}bg-`))).toBe(true)
    }
    for (const token of ['odd:bg-card', 'even:bg-row-stripe', 'hover:bg-row-hover']) expect(tokens).not.toContain(token)
    //  Nền hàng phải đục (ô cột ghim lấy nền của hàng): không lớp nền nào có alpha kiểu `/40`.
    expect(tokens.filter((token) => token.includes('bg-') && token.includes('/'))).toEqual([])
    const scrapBalance = screen.getByText('Chờ hủy', { exact: true }).closest('tr')!
    expect(within(scrapBalance).getByText('không tính vào tồn')).toBeInTheDocument()
    expect(within(scrapBalance).getByText('10')).toBeInTheDocument()
    //  Phiếu chuyển sang Chờ hủy ra hai dòng; dòng vào Chờ hủy ghi không tính, Tồn sau bằng Tồn của lô (L-4).
    const scrapRow = (await screen.findByText('Kho DEMO Cần Thơ › Chờ hủy')).closest('tr')!
    expect(within(scrapRow).getByText('không tính vào tồn')).toBeInTheDocument()
    expect(within(scrapRow).getByText('200')).toBeInTheDocument()
    expect(screen.getByText('Tồn sau không gồm hàng Chờ hủy, Giữ hộ.')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'DEMO-NAP01' })).toHaveAttribute('href', '/inventory/items/DEMO-NAP01')
  })

  it('phiếu kho của lô 10 dòng một trang, đổi trang chỉ đổi bảng; bấm số phiếu mở phiếu', async () => {
    const { user } = openPage(appRoutes.inventory.stockLot(1))
    await screen.findByText('Lô DEMO-L01')
    const firstDoc = await screen.findByRole('link', { name: 'PK-DEMO-00125' })
    expect(firstDoc).toHaveAttribute('href', '/inventory/docs/125')
    //  Lô không có ngăn Chờ hủy, Giữ hộ: dòng Tổng không kèm chữ nhỏ.
    expect(screen.getByText('Tổng tồn của lô')).toBeInTheDocument()
    expect(screen.queryByText('không gồm Chờ hủy, Giữ hộ')).not.toBeInTheDocument()
    expect(screen.getAllByRole('link', { name: /^PK-DEMO-/ })).toHaveLength(10)
    await user.click(screen.getByRole('button', { name: 'Trang sau' }))
    expect(await screen.findByRole('link', { name: 'PK-DEMO-00115' })).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'PK-DEMO-00125' })).not.toBeInTheDocument()
    expect(screen.getByText('Lô DEMO-L01')).toBeInTheDocument()
  })

  it('xếp phiếu theo Xuất thì ghi Tồn sau tính theo thứ tự ngày; đổi cách xếp về trang 1', async () => {
    const { user, router } = openPage(appRoutes.inventory.stockLot(1))
    await screen.findByRole('link', { name: 'PK-DEMO-00125' })
    expect(screen.queryByText('Tồn sau tính theo thứ tự ngày.')).not.toBeInTheDocument()
    expect(screen.queryByText('Tồn sau không gồm hàng Chờ hủy, Giữ hộ.')).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Trang sau' }))
    await screen.findByRole('link', { name: 'PK-DEMO-00115' })
    await user.click(header('Xuất'))
    await waitFor(() => expect(router.state.location.search).toContain('phieu.sort_by=qty_out'))
    expect(await screen.findByText('Tồn sau tính theo thứ tự ngày.')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Trang 1' })).toHaveAttribute('aria-current', 'page')
  })

  it('lô có seri thì có thẻ Số seri của lô, hỏi seri theo đúng lô', async () => {
    openPage(appRoutes.inventory.stockLot(9))
    expect(await screen.findByText('Số seri của lô')).toBeInTheDocument()
    expect(serials.calls.at(-1)).toMatchObject({ lot_id: 9, product_id: 11, page: 1, page_size: 10 })
  })

  it('nút Sửa (theo can_edit của máy chủ) mở hộp Chi tiết lô đang có, không có nút Mở trang lô', async () => {
    const { user } = openPage(appRoutes.inventory.stockLot(1))
    await user.click(await screen.findByRole('button', { name: 'Sửa' }))
    expect(screen.getByRole('dialog')).toHaveTextContent('hộp lô 1 trên trang lô')
  })

  it('lô không có hoặc ngoài phạm vi: ghi Không tìm thấy lô, có đường về danh sách', async () => {
    openPage(appRoutes.inventory.stockLot(999))
    expect(await screen.findByText('Không tìm thấy lô')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Về danh sách lô' })).toHaveAttribute('href', '/inventory/lots')
  })
})
