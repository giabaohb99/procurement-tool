import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { resetMockDb } from '../mock/mock-db'
import { ProductionOrderListPage } from './production-order-list-page'

import { DATA_SOURCE } from '../api/data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


const state = vi.hoisted(() => ({ perms: new Set<string>() }))

vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: vi.fn(async () => true) }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))

function Where() {
  const location = useLocation()
  return <div data-testid="where">{location.pathname + location.search}</div>
}

function renderPage(url = '/production/orders') {
  return render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <MemoryRouter initialEntries={[url]}>
        <Routes>
          <Route path="/production/orders" element={<ProductionOrderListPage />} />
          <Route path="*" element={<Where />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  resetMockDb()
  state.perms = new Set(['production_order.read', 'production_order.create', 'production_request.read'])
})

describe('M5 Đơn hàng sản xuất (dữ liệu mẫu)', () => {
  it('hiện danh sách đơn, số trên hai thẻ, bấm dòng mở chi tiết', async () => {
    renderPage()
    expect(await screen.findByText('DHSX00050')).toBeInTheDocument()
    expect(screen.getByRole('tab', { name: /Danh sách đơn \(22\)/ })).toBeInTheDocument()
    expect(screen.getByRole('tab', { name: /Chờ lên đơn \(\d+\)/ })).toBeInTheDocument()
    fireEvent.click(screen.getByText('DHSX00050'))
    expect(await screen.findByTestId('where')).toHaveTextContent('/production/orders/50')
  })

  it('nút Xuất Excel và cột ô chọn chỉ có khi được quyền xuất', async () => {
    renderPage()
    await screen.findByText('DHSX00050')
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).toBeNull()
    expect(screen.queryByRole('checkbox')).toBeNull()
  })

  it('ở thẻ Chờ lên đơn không còn nút Lên đơn đầu trang (chỉ nút của bảng)', async () => {
    renderPage('/production/orders?view=waiting')
    await screen.findByText('HH-E')
    expect(screen.getAllByRole('button', { name: /^Lên đơn/ })).toHaveLength(1)
  })

  it('không có quyền lên đơn: không thẻ Chờ lên đơn, không nút tạo', async () => {
    state.perms = new Set(['production_order.read'])
    renderPage('/production/orders?view=waiting')
    expect(await screen.findByText('DHSX00050')).toBeInTheDocument()
    expect(screen.queryByRole('tab', { name: /Chờ lên đơn/ })).toBeNull()
    expect(screen.queryByRole('button', { name: /Lên đơn/ })).toBeNull()
    expect(screen.queryByRole('button', { name: /Đơn không từ yêu cầu/ })).toBeNull()
  })

  it('Quản lý sản xuất (không create, có approve và cancel) vẫn thấy thẻ Chờ lên đơn nhưng không tick, không Lên đơn', async () => {
    state.perms = new Set(['production_order.read', 'production_order.approve', 'production_order.cancel'])
    renderPage('/production/orders?view=waiting&wq=YCSX00027')
    expect(await screen.findByText('HH-E')).toBeInTheDocument()
    expect(screen.getByRole('tab', { name: /Chờ lên đơn/ })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /^Lên đơn/ })).toBeNull()
    expect(screen.queryByRole('checkbox')).toBeNull()
    expect(screen.getByRole('button', { name: 'Đã bỏ phần còn lại' })).toBeInTheDocument()
  })

  it('lọc Chờ tôi duyệt chỉ còn đơn đang có nhánh chờ duyệt', async () => {
    renderPage()
    await screen.findByText('DHSX00050')
    fireEvent.click(screen.getByRole('button', { name: 'Chờ tôi duyệt' }))
    await waitFor(() => expect(screen.queryByText('DHSX00050')).toBeNull())
    expect(screen.getByText('DHSX00044')).toBeInTheDocument()
    expect(screen.getByText('DHSX00032')).toBeInTheDocument()
  })

  it('thẻ Chờ lên đơn: dòng ghi trên URL được đánh dấu sẵn, Lên đơn sang trang tạo đơn', async () => {
    renderPage('/production/orders?view=waiting&lines=2201,2202')
    expect(await screen.findAllByText('YCSX00022')).not.toHaveLength(0)
    fireEvent.click(screen.getByRole('button', { name: 'Lên đơn (2 dòng)' }))
    expect(await screen.findByTestId('where')).toHaveTextContent('/production/orders/new?lines=2201,2202')
  })

  it('Bỏ phần còn lại bắt lý do, dòng rời thẻ, xem được ở Đã bỏ và Hoàn lại', async () => {
    renderPage('/production/orders?view=waiting&wq=YCSX00027')
    await screen.findByText('HH-E')
    fireEvent.click(screen.getByRole('button', { name: 'Bỏ phần còn lại' }))
    const dialog = await screen.findByRole('dialog')
    const confirmButton = within(dialog).getByRole('button', { name: 'Bỏ phần còn lại' })
    //  Plan điều 37: lý do trống hay toàn khoảng trắng báo ngay tại ô, không gửi đi.
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: '   ' } })
    fireEvent.click(confirmButton)
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    fireEvent.change(within(dialog).getByRole('textbox'), { target: { value: 'Kinh doanh không cần nữa' } })
    fireEvent.click(confirmButton)
    expect(await screen.findByText('Không có dòng nào khớp.')).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: 'Đã bỏ phần còn lại' }))
    expect(await screen.findByText('Kinh doanh không cần nữa')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /Hoàn lại/ }))
    expect(await screen.findByText('Không có dòng nào đã bỏ phần còn lại.')).toBeInTheDocument()
  })
})
