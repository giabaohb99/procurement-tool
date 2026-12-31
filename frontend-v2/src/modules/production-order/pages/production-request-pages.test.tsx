import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { toastError } = vi.hoisted(() => ({ toastError: vi.fn() }))
vi.mock('sonner', () => ({
  toast: { error: toastError, success: vi.fn(), warning: vi.fn(), info: vi.fn() },
}))
const confirmMock = vi.hoisted(() =>
  vi.fn(async (_options: { title: string; message: string }) => true),
)
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: confirmMock }))

const denied = new Set<string>()
//  Bài kiểm trang chạy trên kho mẫu, không theo công tắc chung.
const source = vi.hoisted(() => ({ orderMock: false }))
vi.mock('../api/data-source', () => ({
  isMock: (area: string) => area !== 'order' || source.orderMock,
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (_entity: string, action: string) => !denied.has(action),
    canAccess: () => true,
  }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { productionRequestApi } from '../api/production-request-api'
import * as mockApi from '../api/production-request-mock'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionRequestDetailPage } from './production-request-detail-page'
import { ProductionRequestFormPage } from './production-request-form-page'
import { ProductionRequestListPage } from './production-request-list-page'
import { productionOrderRoutes } from '../nav'

const routes = appRoutes.production

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: routes.requests, element: <ProductionRequestListPage /> },
      { path: routes.requestNew, element: <ProductionRequestFormPage /> },
      { path: `${routes.requests}/:id`, element: <ProductionRequestDetailPage /> },
      { path: '*', element: <p>trang khác</p> },
    ],
    { initialEntries: [url] },
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, user: userEvent.setup() }
}

const stored = (id: number) => getMockDb().requests.find((row) => row.id === id)!

beforeEach(() => {
  resetMockDb()
  denied.clear()
  toastError.mockClear()
  confirmMock.mockReset()
  confirmMock.mockResolvedValue(true)
  localStorage.clear()
})

describe('M1 danh sách Yêu cầu sản xuất', () => {
  it('đủ cột đúng thứ tự, bấm dòng mở chi tiết', async () => {
    const { router, user } = openPage(routes.requests)
    await screen.findByText('YCSX00028')
    const headers = screen.getAllByRole('columnheader').map((cell) => cell.textContent?.trim())
    expect(headers.filter(Boolean)).toEqual([
      'Số yêu cầu',
      'Ngày lập',
      'Công ty',
      'Thương hiệu',
      'Sản phẩm',
      'Dự kiến có hàng',
      'Đã nhận về',
      'Trạng thái',
      'Đang vướng',
      'Người lập',
    ])
    //  Điều 71: yêu cầu đã duyệt thì cột Dự kiến có hàng ghi ngày (hoặc Chưa có ngày); chưa duyệt thì trống.
    const expectedColumn = screen
      .getAllByRole('columnheader')
      .findIndex((cell) => cell.textContent?.trim() === 'Dự kiến có hàng')
    const cellOf = (code: string) =>
      screen.getByText(code).closest('tr')!.querySelectorAll('td')[expectedColumn].textContent
    expect(cellOf('YCSX00012')).toMatch(/\d{2}\/\d{2}\/\d{4}|Chưa có ngày/)
    await user.click(screen.getByText('YCSX00023').closest('tr')!.querySelectorAll('td')[2])
    expect(router.state.location.pathname).toBe(routes.requestDetail(23))
  })

  it('lọc theo đường dẫn; không khớp gì thì hiện câu rỗng', async () => {
    openPage(`${routes.requests}?status=20`)
    await screen.findByText('YCSX00023')
    expect(screen.queryByText('YCSX00024')).not.toBeInTheDocument()
  })

  it('không có yêu cầu nào khớp', async () => {
    openPage(`${routes.requests}?q=khongcogi`)
    expect(await screen.findByText('Không có yêu cầu nào khớp.')).toBeInTheDocument()
  })

  it('nút Đang vướng chỉ để lại yêu cầu có nhãn vướng', async () => {
    const { router, user } = openPage(routes.requests)
    await screen.findByText('YCSX00028')
    await user.click(screen.getAllByRole('button', { name: 'Đang vướng' })[0])
    await waitFor(() => expect(screen.queryByText('YCSX00028')).not.toBeInTheDocument())
    expect(router.state.location.search).toContain('blocked=1')
  })

  it('không có quyền lập thì không thấy nút Thêm', async () => {
    denied.add('create')
    openPage(routes.requests)
    await screen.findByText('YCSX00028')
    expect(screen.queryByRole('button', { name: 'Thêm' })).not.toBeInTheDocument()
  })

  it('số đếm của từng trạng thái không đổi khi đang lọc trạng thái', async () => {
    const all = await mockApi.listRequests({ page: 1, page_size: 100 })
    const drafts = await mockApi.listRequests({ page: 1, page_size: 100, status: '10' })
    expect(drafts.items.map((row) => row.code)).toEqual(['YCSX00024'])
    expect(drafts.status_counts).toEqual(all.status_counts)
  })
})

describe('M2 chi tiết Yêu cầu sản xuất', () => {
  it('chín thẻ đúng thứ tự, đơn liên kết và nhập kho tải riêng', async () => {
    openPage(routes.requestDetail(12))
    await screen.findByRole('heading', { name: 'YCSX00012' })
    await screen.findAllByText(/^DHSX/)
    const titles = [...document.querySelectorAll('[data-slot=card-title]')].map(
      (node) => node.textContent,
    )
    expect(titles).toEqual([
      'Thông tin chung',
      'Sản phẩm yêu cầu và tiến độ',
      'NVL khách mang qua, vật tư khác',
      'Định mức và vật tư ước lượng',
      'Đơn hàng sản xuất liên kết',
      'Nhập kho',
      'Lịch sử phê duyệt',
      'Trao đổi',
      'Lịch sử thao tác',
    ])
  })

  it('thẻ đang gập thì không gọi dữ liệu, mở ra mới gọi', async () => {
    const orders = vi.spyOn(productionRequestApi, 'orders')
    localStorage.clear()
    const { user } = openPage(routes.requestDetail(12))
    await screen.findAllByText(/^DHSX/)
    await user.click(screen.getByRole('button', { name: /Thu gọn.*Đơn hàng sản xuất liên kết/ }))
    cleanup()
    orders.mockClear()
    const again = openPage(routes.requestDetail(12))
    await screen.findByRole('heading', { name: 'YCSX00012' })
    expect(orders).not.toHaveBeenCalled()
    await again.user.click(screen.getByRole('button', { name: /Mở.*Đơn hàng sản xuất liên kết/ }))
    expect((await screen.findAllByText(/^DHSX/)).length).toBeGreaterThan(0)
    expect(orders).toHaveBeenCalledTimes(1)
    orders.mockRestore()
  })

  it('viết trao đổi trên yêu cầu; đang chờ duyệt thì lịch sử phê duyệt ghi Đang chờ phản hồi', async () => {
    const { user } = openPage(routes.requestDetail(23))
    expect(await screen.findByText('Đang chờ phản hồi')).toBeInTheDocument()
    await user.type(await screen.findByLabelText('Nội dung trao đổi'), 'Giao trước ngày 20')
    await user.click(screen.getByRole('button', { name: 'Gửi' }))
    expect(await screen.findByText('Giao trước ngày 20')).toBeInTheDocument()
  })

  it('yêu cầu chờ duyệt: bấm Duyệt thì sang chờ lên đơn và hiện nút Lên đơn', async () => {
    const { user } = openPage(routes.requestDetail(23))
    await user.dblClick(await screen.findByRole('button', { name: 'Duyệt' }))
    expect(await screen.findByRole('button', { name: 'Lên đơn' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Duyệt' })).not.toBeInTheDocument()
    expect(screen.getByText('Đã duyệt, chờ lên đơn')).toBeInTheDocument()
  })

  it('trả lại phải ghi lý do, lý do hiện ở thẻ Thông tin chung', async () => {
    const { user } = openPage(routes.requestDetail(23))
    await user.click(await screen.findByRole('button', { name: 'Trả lại' }))
    const dialog = await screen.findByRole('dialog')
    const confirm = within(dialog).getByRole('button', { name: 'Trả lại' })
    await user.type(within(dialog).getByRole('textbox'), '  ')
    await user.click(confirm)
    expect(within(dialog).getByText('Cần ghi lý do')).toBeInTheDocument()
    await user.type(within(dialog).getByRole('textbox'), 'Thiếu ngày')
    await user.click(confirm)
    expect(await screen.findByText('Lý do trả lại:')).toBeInTheDocument()
    expect(stored(23).reason).toBe('Thiếu ngày')
  })

  it('nút cây viết mở popup chỉ xem, đủ bốn số tiến độ, không có nút ghi', async () => {
    const { user } = openPage(routes.requestDetail(12))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    for (const label of [
      'Đã lên đơn',
      'NCC đã làm',
      'Đã nhận về',
      'Còn chờ lên đơn',
      'NVL khách mang qua',
    ]) {
      expect(within(dialog).getByText(label)).toBeInTheDocument()
    }
    expect(within(dialog).queryByRole('button', { name: 'Ghi vào dòng' })).not.toBeInTheDocument()
    expect(within(dialog).queryByRole('textbox')).not.toBeInTheDocument()
  })

  it('mã không có thật thì báo không tìm thấy', async () => {
    openPage(routes.requestDetail(9999))
    expect(await screen.findByText('Không tìm thấy yêu cầu sản xuất')).toBeInTheDocument()
  })

  it('đơn đã hủy vẫn tính số đã nhận về, phần chưa nhận quay lại chờ lên đơn', async () => {
    const db = getMockDb()
    const line = stored(28).lines[0]
    const [order] = db.orders.filter((row) => row.receipts.length > 0)
    db.orders = [
      {
        ...order,
        closed: false,
        manual: { status: 180, reason: 'Dừng', by_name: '', at: '2026-12-26' },
        lines: [{ ...order.lines[0], request_line_id: line.id, qty_ordered: 500 }],
        receipts: [
          {
            ...order.receipts[0],
            order_line_id: order.lines[0].id,
            kind: 4,
            qty: 200,
            is_cancelled: false,
          },
        ],
      },
    ]
    const [detail] = (await mockApi.getRequest(28)).lines
    //  Yêu cầu 10 thùng x 60 = 600; đơn 500 đã hủy, về 200: còn chờ 400.
    expect([detail.qty_received, detail.qty_ordered, detail.qty_remaining].map(Number)).toEqual([
      200, 200, 400,
    ])
  })
})

describe('M3 tạo và sửa Yêu cầu sản xuất', () => {
  it('bỏ trống mà bấm Gửi duyệt: báo đúng ô thiếu, không gửi gì', async () => {
    const before = getMockDb().requests.length
    const { user } = openPage(routes.requestNew)
    await user.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
    //  Chưa lưu thì chưa có số (máy cấp ở lần lưu đầu): ẩn hẳn ô Số yêu cầu (góp ý chủ dự án 29/12).
    expect(screen.queryByText('Số yêu cầu')).toBeNull()
    expect(screen.queryByText(/phiếu nháp/)).toBeNull()
    for (const message of [
      'Chọn mã hàng',
      'Nhập số thùng hoặc số chai, gói',
      'Mỗi dòng cần ngày cần hàng',
    ]) {
      expect(await screen.findByText(message, { selector: 'p' })).toBeInTheDocument()
    }
    expect(screen.getByText('Chọn công ty', { selector: 'p' })).toBeInTheDocument()
    expect(screen.getByText('Chọn thương hiệu', { selector: 'p' })).toBeInTheDocument()
    expect(getMockDb().requests).toHaveLength(before)
  })

  it('lưu nháp được khi thiếu ngày và số lượng; gửi duyệt thì báo đúng dòng thiếu ngay trên trang chi tiết, vẫn là nháp', async () => {
    stored(24).lines[1].box_qty = 0
    stored(24).lines[1].need_date = ''
    const { router, user } = openPage(routes.requestDetail(24))
    await user.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
    expect(
      await screen.findByText('Mỗi dòng cần ngày cần hàng', { selector: 'p' }),
    ).toBeInTheDocument()
    expect(
      screen.getByText('Nhập số thùng hoặc số chai, gói', { selector: 'p' }),
    ).toBeInTheDocument()
    expect(stored(24).base_status).toBe(10)
    await user.type(screen.getByLabelText('Ghi chú'), 'lưu tạm')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(stored(24).note).toBe('lưu tạm'))
    expect(stored(24).base_status).toBe(10)
    expect(router.state.location.pathname).toBe(routes.requestDetail(24))
  })

  it('lập đủ rồi Gửi duyệt: gõ ngày thiếu năm, bấm đúp chỉ ra một yêu cầu, sang trang chi tiết không bị hỏi', async () => {
    const before = getMockDb().requests.length
    const { router, user } = openPage(routes.requestNew)
    const pick = async (name: string, option: RegExp) => {
      await user.click(
        await screen
          .findByRole('button', { name })
          .catch(() => screen.getByRole('combobox', { name })),
      )
      await user.click(await screen.findByText(option))
    }
    await pick('Công ty', /^Công ty A$/)
    await pick('Thương hiệu', /^Thương hiệu X$/)
    await pick('Mã hàng dòng 1', /^HH-A$/)
    const cartons = screen.getByRole('textbox', { name: 'Số thùng dòng 1' })
    await user.clear(cartons)
    await user.type(cartons, '50')
    await waitFor(() =>
      expect(screen.getByRole('textbox', { name: 'Số chai, gói dòng 1' })).toHaveValue('5.000'),
    )
    await user.type(screen.getByRole('textbox', { name: 'Ngày yêu cầu sẵn kho dòng 1' }), '20/1')
    await user.tab()
    //  Hai ô bắt buộc chưa trả lời thì không gửi được.
    await user.click(screen.getByRole('button', { name: 'Gửi duyệt' }))
    expect(screen.getAllByText('Chọn Không có, hoặc nhập danh sách', { selector: '[data-line-error]' })).toHaveLength(2)
    for (const button of screen.getAllByRole('button', { name: 'Không có' })) await user.click(button)
    await user.dblClick(screen.getByRole('button', { name: 'Gửi duyệt' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.requestDetail(29)))
    expect(getMockDb().requests).toHaveLength(before + 1)
    expect(stored(29)).toMatchObject({
      code: 'YCSX00029',
      base_status: 20,
      company_id: 1,
      brand_name: 'Thương hiệu X',
    })
    expect(stored(29).lines[0]).toMatchObject({ product_id: 1, box_qty: 50, qty: 5000 })
    expect(stored(29).lines[0].need_date).toMatch(/-01-20$/)
    expect(screen.queryByText('Rời trang khi chưa lưu')).not.toBeInTheDocument()
  })

  it('popup dòng: ghi vào dòng rồi lưu thì ô phụ còn nguyên; đóng popup thì bỏ', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 2' }))
    let dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByLabelText('Yêu cầu khác'), 'Bỏ đi')
    await user.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())

    await user.click(screen.getByRole('button', { name: 'Chi tiết dòng 2' }))
    dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByLabelText('Yêu cầu khác')).toHaveValue('')
    await user.type(within(dialog).getByLabelText('Yêu cầu khác'), 'Dán tem phụ')
    await user.click(within(dialog).getByRole('button', { name: 'Ghi vào dòng' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() =>
      expect(stored(24).lines.map((line) => [line.id, line.note])).toEqual([
        [2401, ''],
        [2402, 'Dán tem phụ'],
      ]),
    )
  })

  it('nút xóa dòng chỉ có khi còn hơn một dòng; dòng đã lưu hỏi trước, xóa dòng đầu không làm lệch dòng sau (L28)', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.click(await screen.findByRole('button', { name: 'Xóa dòng 1' }))
    await waitFor(() =>
      expect(screen.queryByRole('button', { name: /^Xóa dòng/ })).not.toBeInTheDocument(),
    )
    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(confirmMock.mock.calls[0][0].title).toBe('Xóa dòng 1')
    //  Tên còn ở bảng sản phẩm, thẻ NVL khách mang qua và thẻ định mức; dòng đã xóa thì mất ở cả ba.
    expect(screen.getAllByText(/^Hàng hóa E/)).toHaveLength(3)
  })

  it('dòng mới thêm chưa lưu thì xóa ngay, không hỏi; bấm Giữ lại thì dòng đã lưu còn nguyên (L28)', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.click(await screen.findByRole('button', { name: 'Thêm SP' }))
    await user.click(screen.getByRole('button', { name: 'Xóa dòng 3' }))
    expect(confirmMock).not.toHaveBeenCalled()
    expect(screen.queryByRole('button', { name: 'Xóa dòng 3' })).not.toBeInTheDocument()
    confirmMock.mockResolvedValueOnce(false)
    await user.click(screen.getByRole('button', { name: 'Xóa dòng 1' }))
    expect(confirmMock).toHaveBeenCalledTimes(1)
    expect(screen.getByRole('button', { name: 'Xóa dòng 2' })).toBeInTheDocument()
  })

  it('ngày gõ sai thì không cho lưu', async () => {
    const before = stored(24).lines[0].need_date
    const { router, user } = openPage(routes.requestDetail(24))
    const date = await screen.findByRole('textbox', { name: 'Ngày yêu cầu sẵn kho dòng 1' })
    await user.clear(date)
    await user.type(date, '31/02')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByText('Ngày không hợp lệ')).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(routes.requestDetail(24))
    expect(stored(24).lines[0].need_date).toBe(before)
  })

  it('yêu cầu đã duyệt: trang chi tiết chỉ xem, không có Lưu, không có ô nhập; nút mở dòng là con mắt', async () => {
    openPage(routes.requestDetail(12))
    await screen.findByRole('heading', { name: 'YCSX00012' })
    expect(screen.queryByRole('button', { name: 'Lưu' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Sửa' })).not.toBeInTheDocument()
    expect(screen.queryByRole('textbox')).not.toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Chi tiết dòng 1' })).toHaveAttribute(
      'title',
      'Xem chi tiết dòng',
    )
  })

  it('đường sửa cũ /requests/:id/edit chuyển thẳng về trang chi tiết', async () => {
    const route = productionOrderRoutes.find((item) => item.path === `${routes.requests}/:id/edit`)!
    const response = (await (
      route.loader as unknown as (args: { params: { id: string } }) => Promise<Response> | Response
    )({
      params: { id: '24' },
    })) as Response
    expect(response.status).toBe(302)
    expect(response.headers.get('Location')).toBe(routes.requestDetail(24))
  })

  it('rời trang khi đang gõ dở thì hỏi', async () => {
    //  Hộp hỏi là `confirm` (đã thay bằng hàm giả ở đầu tệp): trả lời Ở lại thì trang không rời. Không đặt câu trả lời thì
    //  hàm giả trả Rời trang, bài kiểm chập chờn theo tốc độ máy (Agent 4 rà 3c11c98fd).
    confirmMock.mockResolvedValue(false)
    const { user } = openPage(routes.requestNew)
    await user.type(await screen.findByLabelText('Ghi chú'), 'a')
    await user.click(screen.getByRole('button', { name: 'Hủy' }))
    await waitFor(() =>
      expect(confirmMock).toHaveBeenCalledWith(
        expect.objectContaining({ title: 'Rời trang khi chưa lưu' }),
      ),
    )
    expect(screen.getByLabelText('Ghi chú')).toHaveValue('a')
  })
})

describe('sửa thẳng trên trang chi tiết (plan điều 60, L25, L26)', () => {
  it('nháp: không có nút Sửa; Lưu mờ khi chưa đổi gì và đứng cuối; gõ rồi Lưu thì ghi, Lưu mờ lại', async () => {
    const { user } = openPage(routes.requestDetail(24))
    const save = await screen.findByRole('button', { name: 'Lưu' })
    expect(screen.queryByRole('button', { name: 'Sửa' })).not.toBeInTheDocument()
    expect(save).toHaveAttribute('aria-disabled', 'true')
    //  Nút Lưu đứng sau mọi nút đầu trang, như Đơn mua hàng.
    for (const name of ['Nhân bản', 'Hủy', 'Gửi duyệt']) {
      expect(
        screen.getByRole('button', { name }).compareDocumentPosition(save) &
          Node.DOCUMENT_POSITION_FOLLOWING,
      ).toBeTruthy()
    }
    await user.click(save)
    expect(stored(24).note).toBe('')
    await user.type(screen.getByLabelText('Ghi chú'), 'giao trước Tết')
    expect(save).toHaveAttribute('aria-disabled', 'false')
    await user.click(save)
    await waitFor(() => expect(stored(24).note).toBe('giao trước Tết'))
    await waitFor(() =>
      expect(screen.getByRole('button', { name: 'Lưu' })).toHaveAttribute('aria-disabled', 'true'),
    )
    expect(screen.getByLabelText('Ghi chú')).toHaveValue('giao trước Tết')
  })

  it('còn thay đổi chưa lưu thì khóa Nhân bản và Hủy, ghi lý do', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.type(await screen.findByLabelText('Ghi chú'), 'x')
    expect(screen.getByRole('button', { name: 'Nhân bản' })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Nhân bản' }).parentElement).toHaveAttribute(
      'title',
      'Lưu thay đổi trước đã',
    )
    expect(screen.getByRole('button', { name: 'Hủy' })).toBeDisabled()
  })

  it('nháp ẩn thẻ Đơn hàng sản xuất liên kết và Nhập kho; đã duyệt thì hiện', async () => {
    openPage(routes.requestDetail(24))
    await screen.findByRole('heading', { name: 'YCSX00024' })
    expect(screen.queryByText('Đơn hàng sản xuất liên kết')).not.toBeInTheDocument()
    expect(screen.queryByText('Nhập kho')).not.toBeInTheDocument()
    cleanup()
    openPage(routes.requestDetail(12))
    expect(await screen.findByText('Đơn hàng sản xuất liên kết')).toBeInTheDocument()
    expect(screen.getByText('Nhập kho')).toBeInTheDocument()
  })

  it('popup dòng ở trang chi tiết nháp: sửa được ngày yêu cầu sẵn kho và NCC đề xuất, xếp theo nhóm', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    //  Nháp cũng đủ nhóm như phiếu đang chạy (plan điều 74).
    for (const title of ['Số lượng và ngày', 'Thông tin thêm', 'Thời gian', 'Tiến độ', 'Từ danh mục sản phẩm']) {
      expect(within(dialog).getByRole('region', { name: title })).toBeInTheDocument()
    }
    const date = within(dialog).getByLabelText('Ngày yêu cầu sẵn kho')
    await user.clear(date)
    await user.type(date, '15/03/2027')
    await user.tab()
    const processor = 'NCC đề xuất'
    await user.click(
      await within(dialog)
        .findByRole('button', { name: processor })
        .catch(() => within(dialog).getByRole('combobox', { name: processor })),
    )
    //  Chọn nơi gia công khác nơi đang ghi trên dòng.
    const current = stored(24).lines[0].wish_processor_id
    const next = current === 1 ? 2 : 1
    await user.click(
      await screen
        .findByRole('option', { name: new RegExp(`Nơi gia công ${next}`) })
        .catch(() => screen.getAllByText(`Nơi gia công ${next}`).at(-1)!),
    )
    await user.click(within(dialog).getByRole('button', { name: 'Ghi vào dòng' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() =>
      expect(stored(24).lines[0]).toMatchObject({
        need_date: '2027-03-15',
        wish_processor_id: next,
      }),
    )
  })

  it('chỉ xem: popup ghi Chưa ghi ở ô trống, có nhóm Tiến độ khi đã duyệt', async () => {
    const { user } = openPage(routes.requestDetail(12))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByRole('region', { name: 'Tiến độ' })).toBeInTheDocument()
    expect(within(dialog).getAllByText('Chưa ghi').length).toBeGreaterThan(0)
  })

  it('L25: phiếu vừa có người lưu thì báo 409, giữ chữ đang gõ; bấm Tải lại thì lấy bản mới', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.type(await screen.findByLabelText('Ghi chú'), 'chữ của tôi')
    //  Người khác lưu trong lúc này.
    ;(stored(24) as { content_version?: number }).content_version = 7
    stored(24).note = 'chữ người khác'
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Phiếu vừa có người sửa')
    expect(screen.getByLabelText('Ghi chú')).toHaveValue('chữ của tôi')
    expect(stored(24).note).toBe('chữ người khác')
    await user.click(screen.getByRole('button', { name: 'Tải lại' }))
    await waitFor(() => expect(screen.getByLabelText('Ghi chú')).toHaveValue('chữ người khác'))
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('gõ rồi trả về đúng chữ cũ thì Lưu mờ lại', async () => {
    const { user } = openPage(routes.requestDetail(24))
    const note = await screen.findByLabelText('Ghi chú')
    await user.type(note, 'a')
    expect(screen.getByRole('button', { name: 'Lưu' })).toHaveAttribute('aria-disabled', 'false')
    await user.type(note, '{Backspace}')
    expect(screen.getByRole('button', { name: 'Lưu' })).toHaveAttribute('aria-disabled', 'true')
  })

  it('L25: lưu xong nhận mốc mới, lưu lần hai không bị 409 nhầm', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.type(await screen.findByLabelText('Ghi chú'), 'một')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(stored(24).note).toBe('một'))
    await user.type(screen.getByLabelText('Ghi chú'), ' hai')
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(stored(24).note).toBe('một hai'))
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })
})

describe('đầu trang gọn, dải khóa, Rút lại và Trả lại để sửa (plan điều 63, 71)', () => {
  it('điều 72: đầu trang chỉ có số và trạng thái; thẻ Thông tin chung đủ trường, trống ghi Chưa có', async () => {
    openPage(routes.requestDetail(12))
    const card = (await screen.findByText('Thông tin chung')).closest<HTMLElement>(
      '[data-slot="card"]',
    )!
    expect(screen.queryByText(/^Lập \d{2}\/\d{2}\/\d{4}/)).not.toBeInTheDocument()
    for (const label of [
      'Công ty',
      'Thương hiệu',
      'Ghi chú',
      'Người lập',
      'Phòng ban',
      'Ngày giờ lập',
      'Yêu cầu sẵn kho sớm nhất',
      'Dự kiến có hàng muộn nhất',
      'Số đơn hàng đã lên',
      'Còn chờ lên đơn',
    ]) {
      expect(within(card).getByText(label)).toBeInTheDocument()
    }
    expect(within(card).getByText(/^\d{2}\/\d{2}\/\d{4} \d{2}:\d{2}:\d{2}$/)).toBeInTheDocument()
    expect(within(card).getByText(/^\d+ đơn$/)).toBeInTheDocument()
    for (const gone of ['Số yêu cầu', 'Duyệt', 'Người duyệt']) {
      expect(within(card).queryByText(gone, { exact: true })).not.toBeInTheDocument()
    }
  })

  it('điều 72: cùng một bộ trường Thông tin chung ở mọi trạng thái có trong dữ liệu mẫu', async () => {
    const LABELS = [
      'Công ty',
      'Thương hiệu',
      'Ghi chú',
      'Người lập',
      'Phòng ban',
      'Ngày giờ lập',
      'Yêu cầu sẵn kho sớm nhất',
      'Dự kiến có hàng muộn nhất',
      'Số đơn hàng đã lên',
      'Còn chờ lên đơn',
    ]
    //  Một yêu cầu đại diện cho mỗi trạng thái (10 nháp, 20 chờ duyệt, 30, 40, 50, 60 bị trả lại, 70 đã hủy).
    const byStatus = new Map<number, number>()
    for (const request of getMockDb().requests) {
      const detail = await productionRequestApi.detail(request.id)
      if (!byStatus.has(detail.status)) byStatus.set(detail.status, request.id)
    }
    expect(byStatus.size).toBeGreaterThanOrEqual(4)
    for (const [status, id] of byStatus) {
      openPage(routes.requestDetail(id))
      const card = (await screen.findByText('Thông tin chung')).closest<HTMLElement>(
        '[data-slot="card"]',
      )!
      const missing = LABELS.filter((label) => !within(card).queryByText(label, { exact: true }))
      expect({ status, missing }).toEqual({ status, missing: [] })
      cleanup()
    }
  })

  it('Agent 6 rà: Còn chờ lên đơn đếm số dòng; Dự kiến có hàng muộn nhất kèm sớm / muộn; ngày sớm nhất theo dòng đang gõ', async () => {
    openPage(routes.requestDetail(12))
    const card = (await screen.findByText('Thông tin chung')).closest<HTMLElement>(
      '[data-slot="card"]',
    )!
    const valueOf = (label: string) =>
      within(card).getByText(label).nextElementSibling?.textContent ?? ''
    expect(valueOf('Còn chờ lên đơn')).toMatch(/^\d+\/\d+ dòng$/)
    expect(valueOf('Dự kiến có hàng muộn nhất')).toMatch(
      /^(Chưa có|\d{2}\/\d{2}\/\d{4}( ?(sớm|muộn) \d+ ngày| ?đúng hẹn)?)$/,
    )
    cleanup()

    const { user } = openPage(routes.requestDetail(24))
    const draftCard = (await screen.findByText('Thông tin chung')).closest<HTMLElement>(
      '[data-slot="card"]',
    )!
    const date = screen.getByRole('textbox', { name: 'Ngày yêu cầu sẵn kho dòng 1' })
    await user.clear(date)
    await user.type(date, '02/01/2027')
    await user.tab()
    await waitFor(() =>
      expect(
        within(draftCard).getByText('Yêu cầu sẵn kho sớm nhất').nextElementSibling,
      ).toHaveTextContent('02/01/2027'),
    )
  })

  it('điều 72: nhãn Thông tin chung bằng nhau, đúng thứ tự ở trang tạo và bảy trạng thái', async () => {
    /** Nhãn của thẻ theo thứ tự trên trang: nhãn ô nhập (label) và nhãn chữ chỉ xem (PlainField). */
    const labelsOfCard = async () => {
      const card = (await screen.findByText('Thông tin chung')).closest<HTMLElement>(
        '[data-slot="card"]',
      )!
      await within(card).findByText('Còn chờ lên đơn')
      return [...card.querySelectorAll('[data-slot="label"]')]
        .map((node) => (node.textContent ?? '').replace('*', '').trim())
        .filter(Boolean)
    }
    openPage(routes.requestNew)
    const expected = await labelsOfCard()
    expect(expected).toEqual([
      'Công ty',
      'Thương hiệu',
      'Ghi chú',
      'Người lập',
      'Phòng ban',
      'Ngày giờ lập',
      'Yêu cầu sẵn kho sớm nhất',
      'Dự kiến có hàng muộn nhất',
      'Số đơn hàng đã lên',
      'Còn chờ lên đơn',
    ])
    cleanup()

    const draft = await productionRequestApi.detail(24)
    const running = await productionRequestApi.detail(12)
    const locked = {
      ...running.actions,
      can_edit: false,
      can_submit: false,
      can_approve: false,
      can_return: false,
    }
    const cases: [string, typeof draft][] = [
      ['nháp', draft],
      [
        'chờ duyệt',
        {
          ...draft,
          status: 20,
          status_label: 'Chờ duyệt',
          actions: { ...draft.actions, can_edit: false, can_submit: false },
        },
      ],
      [
        'bị trả lại',
        { ...draft, status: 60, status_label: 'Bị trả lại', decision_reason: 'Sửa ngày' },
      ],
      ['đang thực hiện', running],
      ['hoàn thành', { ...running, status: 50, status_label: 'Hoàn thành', actions: locked }],
      [
        'đã hủy',
        {
          ...running,
          status: 70,
          status_label: 'Đã hủy',
          decision_reason: 'Không làm nữa',
          actions: locked,
        },
      ],
    ]
    const detail = vi.spyOn(productionRequestApi, 'detail')
    for (const [name, data] of cases) {
      detail.mockResolvedValue(data)
      openPage(routes.requestDetail(data.id))
      expect({ name, labels: await labelsOfCard() }).toEqual({ name, labels: expected })
      cleanup()
    }
    detail.mockRestore()
  })

  it('điều 72: trang tạo cũng đủ trường, chưa có thì ghi Chưa có', async () => {
    openPage(routes.requestNew)
    const card = (await screen.findByText('Thông tin chung')).closest<HTMLElement>(
      '[data-slot="card"]',
    )!
    expect(within(card).getByText('Yêu cầu sẵn kho sớm nhất')).toBeInTheDocument()
    expect(within(card).getAllByText('Chưa có').length).toBeGreaterThanOrEqual(5)
  })

  it('đã lên đơn: dải nói khóa vì sao và đổi ở đâu', async () => {
    openPage(routes.requestDetail(12))
    expect(await screen.findByRole('note')).toHaveTextContent(
      'Đã lên đơn nên khóa. Cần đổi thì ghi ở phần Trao đổi, Sản xuất sửa trên đơn hàng.',
    )
  })

  it('vai không có quyền ghi yêu cầu: dải ghi chỉ xem', async () => {
    denied.add('write')
    openPage(routes.requestDetail(12))
    expect(await screen.findByRole('note')).toHaveTextContent(
      'Yêu cầu do Kinh doanh ghi, vai của bạn chỉ xem.',
    )
  })

  it('đã duyệt mà chưa lên đơn: Trả lại để sửa ghi lý do, yêu cầu về Bị trả lại và sửa được ngay', async () => {
    let target: number | null = null
    for (const request of getMockDb().requests) {
      const detail = await productionRequestApi.detail(request.id)
      if (detail.actions.can_return_approved) {
        target = request.id
        break
      }
    }
    expect(target).not.toBeNull()
    const { user } = openPage(routes.requestDetail(target!))
    expect(await screen.findByRole('note')).toHaveTextContent(
      'Đã duyệt, chưa lên đơn. Cần sửa thì bấm Trả lại để sửa.',
    )
    await user.click(screen.getByRole('button', { name: 'Trả lại để sửa' }))
    const dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByRole('textbox'), 'Đổi ngày giao')
    await user.click(within(dialog).getByRole('button', { name: 'Trả lại để sửa' }))
    await waitFor(() => expect(stored(target!).base_status).toBe(60))
    expect(stored(target!).reason).toBe('Đổi ngày giao')
    expect(await screen.findByRole('button', { name: 'Lưu' })).toBeInTheDocument()
  })

  it('nháp sửa được thì không có dải khóa', async () => {
    openPage(routes.requestDetail(24))
    await screen.findByRole('heading', { name: 'YCSX00024' })
    expect(screen.queryByRole('note')).not.toBeInTheDocument()
  })
})

describe('bảng nhập lúc nháp (plan điều 62, 71, L09)', () => {
  it('cột Sản phẩm gộp mã, tên, đơn vị; dải dưới dòng mời ghi khi chưa có, bấm là mở popup dòng', async () => {
    const { user } = openPage(routes.requestNew)
    await user.click(
      await screen
        .findByRole('button', { name: 'Mã hàng dòng 1' })
        .catch(() => screen.getByRole('combobox', { name: 'Mã hàng dòng 1' })),
    )
    await user.click(await screen.findByText(/^HH-A$/))
    expect(screen.getByText('Hàng hóa A · Gói')).toBeInTheDocument()
    const strip = screen.getByTestId('line-extras-1')
    await user.click(
      within(strip).getByRole('button', {
        name: 'Thêm loại yêu cầu, mã BDM BTP, ghi chú',
      }),
    )
    const dialog = await screen.findByRole('dialog')
    await user.type(within(dialog).getByLabelText('Mã BDM BTP'), 'BDM-A-01')
    await user.click(within(dialog).getByRole('combobox', { name: 'Loại yêu cầu' }))
    await user.click(await screen.findByRole('option', { name: 'Xử lý' }))
    await user.click(within(dialog).getByRole('button', { name: 'Ghi vào dòng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(strip).toHaveTextContent('Loại: Xử lý')
    expect(strip).toHaveTextContent('Mã BDM BTP: BDM-A-01')
    expect(within(strip).getByRole('button', { name: 'Sửa' })).toBeInTheDocument()
  })

  it('L07: Mã BDM BTP gợi ý theo mã hàng; mã ngoài danh mục vẫn ghi được, máy nhắc', async () => {
    const { user } = openPage(routes.requestDetail(24))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    const field = within(dialog).getByLabelText('Mã BDM BTP')
    await user.type(field, 'BDM')
    await waitFor(() =>
      expect(dialog.querySelectorAll('datalist option').length).toBeGreaterThan(0),
    )
    const suggestion = (dialog.querySelector('datalist option') as HTMLOptionElement).value
    await user.clear(field)
    await user.type(field, suggestion)
    await waitFor(() =>
      expect(
        within(dialog).queryByText('Mã chưa có trong danh mục định mức'),
      ).not.toBeInTheDocument(),
    )
    await user.clear(field)
    await user.type(field, 'MA-LA-99')
    expect(
      await within(dialog).findByText('Mã chưa có trong danh mục định mức'),
    ).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Ghi vào dòng' }))
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() =>
      expect((stored(24).lines[0] as { bdm_btp_code?: string }).bdm_btp_code).toBe('MA-LA-99'),
    )
  })

  it('L09: ngày yêu cầu sẵn kho trước ngày lập thì nhắc, vẫn lưu được', async () => {
    const { user } = openPage(routes.requestDetail(24))
    const date = await screen.findByRole('textbox', { name: 'Ngày yêu cầu sẵn kho dòng 1' })
    await user.clear(date)
    await user.type(date, '01/01/2020')
    await user.tab()
    expect(await screen.findByText('Trước ngày lập yêu cầu')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(stored(24).lines[0].need_date).toBe('2020-01-01'))
  })
})

describe('bảng sản phẩm và popup dòng khi chỉ xem (plan điều 62, 68)', () => {
  it('đã duyệt: ba ô số lớn, cột Dự kiến có hàng và ba cột số riêng; nháp không có ô số lớn', async () => {
    openPage(routes.requestDetail(12))
    //  Thẻ Đơn hàng sản xuất liên kết cũng có cột Dự kiến có hàng, nên chỉ đếm ít nhất một.
    expect(
      (await screen.findAllByRole('columnheader', { name: /Dự kiến có hàng/ })).length,
    ).toBeGreaterThan(0)
    for (const name of ['Đã lên đơn', 'NCC đã làm', 'Đã nhận về']) {
      expect(
        screen.getAllByRole('columnheader', { name: new RegExp(name) }).length,
      ).toBeGreaterThan(0)
    }
    //  Ba ô số lớn: mỗi ô một nhãn và một phần trăm.
    const tiles = screen.getAllByText(/^\d+%$/)
    expect(tiles.length).toBeGreaterThanOrEqual(3)
    expect(screen.queryByRole('columnheader', { name: /NCC đề xuất/ })).not.toBeInTheDocument()
    cleanup()
    openPage(routes.requestDetail(24))
    await screen.findByRole('heading', { name: 'YCSX00024' })
    expect(screen.queryByText(/^\d+%$/)).not.toBeInTheDocument()
  })

  it('popup đã duyệt: Thời gian là timeline năm mốc, Tiến độ có ba thanh kèm số và phần trăm', async () => {
    const { user } = openPage(routes.requestDetail(12))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    const timeline = within(dialog).getByRole('region', { name: 'Thời gian' })
    for (const label of [
      'Gửi NCC',
      'NCC đủ NVL',
      'Nhận gần nhất',
      'Dự kiến có hàng',
      'Yêu cầu sẵn kho',
    ]) {
      expect(within(timeline).getByText(label)).toBeInTheDocument()
    }
    const progress = within(dialog).getByRole('region', { name: 'Tiến độ' })
    expect(within(progress).getAllByRole('progressbar')).toHaveLength(3)
    //  Điều 72: Đã bỏ, không lên đơn luôn có, bằng 0 thì ghi 0.
    expect(within(progress).getByText('Đã bỏ, không lên đơn').nextElementSibling).toHaveTextContent(
      /^0 /,
    )
    expect(within(progress).getAllByText(/· \d+%$/, { selector: 'span' })).toHaveLength(3)
    //  Agent 6 rà: câu cố định "nhờ Trưởng phòng trả lại" sai lúc chờ duyệt và lúc đã lên đơn, đã bỏ; dải khóa đầu trang nói thay.
    expect(within(dialog).queryByText(/nhờ Trưởng phòng trả lại/)).not.toBeInTheDocument()
  })

  it('hợp đồng 0.9: nhóm Theo từng đơn đọc orders[] trên dòng, không gọi thêm', async () => {
    const real = await productionRequestApi.detail(12)
    const [first, ...rest] = real.lines
    const row = (code: string, expected: string | null) => ({
      order_id: 60,
      order_code: code,
      processor_name: 'Nơi gia công 2',
      qty_ordered: '500',
      expected_date: expected,
      qty_produced: '100',
      qty_received: '0',
    })
    const lines = [
      {
        ...first,
        order_count: 2,
        orders: [row('DHSX09101', '2027-02-01'), row('DHSX09102', null)],
      },
      ...rest,
    ]
    vi.spyOn(productionRequestApi, 'detail').mockResolvedValue({ ...real, lines })
    const orders = vi.spyOn(productionRequestApi, 'orders')
    const { user } = openPage(routes.requestDetail(12))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const perOrder = await within(await screen.findByRole('dialog')).findByRole('region', {
      name: 'Theo từng đơn',
    })
    expect(within(perOrder).getByRole('link', { name: 'DHSX09101' })).toBeInTheDocument()
    expect(within(perOrder).getByRole('link', { name: 'DHSX09102' })).toBeInTheDocument()
    expect(orders.mock.calls.every(([id]) => id === 12)).toBe(true)
    vi.restoreAllMocks()
  })

  it('máy chủ cũ chưa có orders[]: dòng lên từ hai đơn thì đọc thẻ đơn liên kết; một đơn thì không có nhóm', async () => {
    const real = await productionRequestApi.detail(12)
    const [first, second] = real.lines
    const lines = [
      { ...first, order_count: 2, expected_date_count: 1, orders: undefined },
      { ...second, order_count: 1, expected_date_count: 1 },
    ]
    vi.spyOn(productionRequestApi, 'detail').mockResolvedValue({ ...real, lines })
    const order = (code: string, expected: string | null) => ({
      order_id: 50,
      order_code: code,
      order_date: '2026-12-20',
      processor_name: 'Nơi gia công 1',
      request_line_id: first.id,
      product_code: first.product_code,
      status: 30,
      status_label: 'Đã có lịch SX',
      approval_state: 3,
      approval_done: 7,
      approval_total: 7,
      is_manual: false,
      warning: null,
      sent_date: '2026-12-21',
      expected_date: expected,
      qty_ordered: '1000',
      qty_produced: '0',
      qty_received: '0',
    })
    vi.spyOn(productionRequestApi, 'orders').mockResolvedValue({
      order_count: 2,
      can_open_order: true,
      items: [order('DHSX09001', '2027-01-10'), order('DHSX09002', null)],
    })
    const { user } = openPage(routes.requestDetail(12))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    let dialog = await screen.findByRole('dialog')
    const perOrder = await within(dialog).findByRole('region', { name: 'Theo từng đơn' })
    expect(within(perOrder).getByRole('link', { name: 'DHSX09001' })).toBeInTheDocument()
    expect(within(perOrder).getByText('Chưa có ngày')).toBeInTheDocument()
    //  Một đơn chưa có ngày: timeline ghi 1/2 đơn có ngày dưới mốc Dự kiến có hàng (nếu dòng đã có ngày dự kiến).
    await user.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    await user.click(screen.getByRole('button', { name: 'Chi tiết dòng 2' }))
    dialog = await screen.findByRole('dialog')
    expect(within(dialog).queryByRole('region', { name: 'Theo từng đơn' })).toBeNull()
    vi.restoreAllMocks()
  })
})

describe('dòng yêu cầu: kiểu ô và ai được sửa (plan điều 59)', () => {
  async function newLine() {
    const { router, user } = openPage(routes.requestNew)
    await user.click(
      await screen
        .findByRole('button', { name: 'Mã hàng dòng 1' })
        .catch(() => screen.getByRole('combobox', { name: 'Mã hàng dòng 1' })),
    )
    await user.click(await screen.findByText(/^HH-A$/))
    const box = (name: string) => screen.getByRole('textbox', { name: `${name} dòng 1` })
    const typeInto = async (name: string, value: string) => {
      await user.clear(box(name))
      await user.type(box(name), value)
      await user.tab()
    }
    return { router, user, box, typeInto }
  }

  it('quy cách 20: 12 thùng ra 240 chai; 250 chai ra 12,5 thùng (12 thùng lẻ 10); đổi quy cách thì chai giữ nguyên', async () => {
    const { box, typeInto } = await newLine()
    await typeInto('Quy cách thùng', '20')
    await typeInto('Số thùng', '12')
    expect(box('Số chai, gói')).toHaveValue('240')
    await typeInto('Số chai, gói', '250')
    expect(box('Số thùng')).toHaveValue('12,5')
    expect(screen.getByText('12 thùng lẻ 10')).toBeInTheDocument()
    await typeInto('Quy cách thùng', '25')
    expect(box('Số chai, gói')).toHaveValue('250')
    expect(box('Số thùng')).toHaveValue('10')
    expect(screen.queryByText(/thùng lẻ/)).not.toBeInTheDocument()
  })

  it('1.000 chai quy cách 12: lưu gửi đúng 1.000, không nhân ngược từ số thùng', async () => {
    const saveSpy = vi.spyOn(productionRequestApi, 'save')
    const { user, typeInto, router } = await newLine()
    await user.click(
      await screen
        .findByRole('button', { name: 'Công ty' })
        .catch(() => screen.getByRole('combobox', { name: 'Công ty' })),
    )
    await user.click(await screen.findByText(/^Công ty A$/))
    await typeInto('Quy cách thùng', '12')
    await typeInto('Số chai, gói', '1000')
    await user.click(screen.getByRole('button', { name: 'Tạo' }))
    await waitFor(() => expect(router.state.location.pathname).not.toBe(routes.requestNew))
    expect(saveSpy.mock.calls[0][1].lines[0]).toMatchObject({
      qty: '1000',
      qty_carton: '83.333',
      pack_size: 12,
    })
    const id = getMockDb().requests.at(-1)!.id
    expect(stored(id).lines[0]).toMatchObject({ qty: 1000 })
    saveSpy.mockRestore()
  })

  it('thiếu quy cách: nhắc ngay ở ô quy cách, gửi duyệt thì tô đỏ ô đó, không còn câu bấm nút cây viết', async () => {
    const { user, box, typeInto } = await newLine()
    await typeInto('Quy cách thùng', '0')
    expect(screen.getByText('Chưa có quy cách')).toBeInTheDocument()
    await typeInto('Số thùng', '5')
    await user.click(screen.getByRole('button', { name: 'Gửi duyệt' }))
    expect(await screen.findByText('Chưa có quy cách thùng', { selector: 'p' })).toBeInTheDocument()
    expect(box('Quy cách thùng')).toHaveClass('border-destructive')
    expect(screen.queryByText(/bấm nút cây viết/)).not.toBeInTheDocument()
  })

  it('popup dòng ở trang tạo: Loại yêu cầu là ô chọn Mới, Xử lý (không có lựa chọn trống); bốn ô ghi trên đơn chỉ xem', async () => {
    const { user } = await newLine()
    await user.click(screen.getByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    const kind = within(dialog).getByRole('combobox', { name: 'Loại yêu cầu' })
    expect(kind).toHaveTextContent('Mới')
    await user.click(kind)
    expect((await screen.findAllByRole('option')).map((option) => option.textContent)).toEqual([
      'Mới',
      'Xử lý',
    ])
    await user.click(screen.getByRole('option', { name: 'Xử lý' }))
    expect(kind).toHaveTextContent('Xử lý')
    //  Bốn ô ghi trên đơn hàng: ở yêu cầu chỉ là chữ, không gõ được (plan điều 59, 74).
    for (const label of ['NCC duyệt nhãn', 'Khảo sát VTBB', 'Đã dự trù nhãn', 'Đã dự trù BTP']) {
      expect(within(dialog).getByText(label).parentElement).toHaveTextContent(`${label}Chưa lên đơn`)
      expect(within(dialog).queryByLabelText(label)).toBeNull()
    }
    //  Popup sửa được cả ba ô số lượng, cùng cách tính với bảng.
    const field = (label: string) => within(dialog).getByLabelText(label)
    await user.clear(field('Quy cách (gói một thùng)'))
    await user.type(field('Quy cách (gói một thùng)'), '20')
    await user.clear(field('Gói'))
    await user.type(field('Gói'), '250')
    await user.tab()
    expect(field('Thùng')).toHaveValue('12,5')
    expect(within(dialog).getByText('12 thùng lẻ 10')).toBeInTheDocument()
    await user.click(within(dialog).getByRole('button', { name: 'Ghi vào dòng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument())
    expect(screen.getByRole('textbox', { name: 'Số chai, gói dòng 1' })).toHaveValue('250')
    expect(screen.getByRole('textbox', { name: 'Số thùng dòng 1' })).toHaveValue('12,5')
  })

  it('duyệt nhãn, khảo sát, hai mã dự trù ghi trên đơn hàng: yêu cầu không có ô chọn; đã duyệt hay nháp đều chỉ là chữ', async () => {
    const { user } = openPage(routes.requestDetail(12))
    await user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).queryByRole('combobox')).toBeNull()
    for (const label of ['NCC duyệt nhãn', 'Khảo sát VTBB', 'Đã dự trù nhãn', 'Đã dự trù BTP']) {
      expect(within(dialog).getByText(label)).toBeInTheDocument()
    }
    cleanup()

    const draft = openPage(routes.requestDetail(24))
    await draft.user.click(await screen.findByRole('button', { name: 'Chi tiết dòng 1' }))
    const draftDialog = await screen.findByRole('dialog')
    for (const label of ['NCC duyệt nhãn', 'Khảo sát VTBB', 'Đã dự trù nhãn']) {
      expect(within(draftDialog).getByText(label)).toBeInTheDocument()
      expect(within(draftDialog).queryByLabelText(label)).toBeNull()
    }
  })
})

describe('phần còn lại đã bỏ (plan điều 19)', () => {
  it('hiện số đã bỏ dưới Đã lên đơn, phần trăm tính theo số còn hiệu lực', async () => {
    const request = stored(12)
    request.lines = request.lines.slice(0, 1)
    getMockDb().orders.find((row) => row.code === 'DHSX00031')!.lines[0].qty_ordered = 3000
    request.lines[0].skip = {
      qty: 2000,
      reason: 'Kinh doanh chỉ còn cần 3.000',
      by_name: '',
      at: '2026-12-26',
    }
    openPage(routes.requestDetail(12))
    expect(await screen.findByText('đã bỏ 2.000')).toBeInTheDocument()
    expect((await mockApi.getRequest(12)).received_pct).toBe(100)
  })
})

it('Lên đơn mở màn gom theo nơi gia công, đánh dấu sẵn các dòng còn chờ', async () => {
  const { router, user } = openPage(routes.requestDetail(22))
  await user.click(await screen.findByRole('button', { name: 'Lên đơn' }))
  expect(router.state.location.pathname).toBe('/production/requests/to-orders')
  expect(router.state.location.search).toBe('?lines=2201,2202')
})

it('khu đơn còn dữ liệu mẫu thì nút Lên đơn tắt, kèm dòng nhắc', async () => {
  source.orderMock = true
  try {
    openPage(routes.requestDetail(22))
    expect(await screen.findByRole('button', { name: 'Lên đơn' })).toBeDisabled()
    expect(screen.getByText(/phần Đơn hàng sản xuất chưa nối máy chủ/)).toBeInTheDocument()
  } finally {
    source.orderMock = false
  }
})

describe('xuất Excel các yêu cầu đã chọn (plan điều 29)', () => {
  const tick = (code: string) => screen.getByRole('checkbox', { name: new RegExp(code) })

  it('giữ dòng chọn khi sang trang, bỏ khi đổi bộ lọc', async () => {
    const template = getMockDb().requests[0]
    getMockDb().requests.push(
      ...Array.from({ length: 10 }, (_, index) => ({
        ...template,
        id: 100 + index,
        code: `YCSX00${100 + index}`,
      })),
    )
    const exported = vi.spyOn(productionRequestApi, 'export').mockResolvedValue(undefined)
    const { user, router } = openPage(routes.requests)
    await screen.findByText('YCSX00109')
    await user.click(screen.getByRole('button', { name: 'Xuất Excel' }))
    expect(exported).toHaveBeenLastCalledWith({}, [])

    await user.click(tick('YCSX00109'))
    await user.click(tick('YCSX00108'))
    await user.click(screen.getByRole('button', { name: 'Trang sau' }))
    await user.click(await screen.findByRole('checkbox', { name: /YCSX00012/ }))
    await user.click(screen.getByRole('button', { name: 'Xuất Excel (3)' }))
    expect(exported).toHaveBeenLastCalledWith({}, [109, 108, 12])

    await router.navigate(`${routes.requests}?status=20`)
    expect(await screen.findByRole('button', { name: 'Xuất Excel' })).toBeInTheDocument()
    exported.mockRestore()
  })
})

describe('trạng thái yêu cầu theo đơn (plan mục 5.2)', () => {
  /** Yêu cầu 12 rút còn một dòng 5.000 gói, đơn DHSX00031 đặt 5.000 và đã nhận về 3.000. */
  function singleLine() {
    const request = stored(12)
    request.lines = request.lines.slice(0, 1)
    const order = getMockDb().orders.find((row) => row.code === 'DHSX00031')!
    const back = order.receipts.find((row) => row.kind === 4)!
    const cancel = () => {
      order.manual = { status: 180, reason: 'Thử', by_name: '', at: '2026-12-26' }
    }
    return { order, back, cancel }
  }

  it('nhận đủ hàng mà đơn còn mở thì vẫn Đang thực hiện, đóng đơn mới Hoàn thành', async () => {
    const { order, back } = singleLine()
    back.qty = 5000
    expect((await mockApi.getRequest(12)).status_label).toBe('Đang thực hiện')
    order.closed = true
    expect((await mockApi.getRequest(12)).status_label).toBe('Hoàn thành')
  })

  it('đơn 5.000 về 3.000 rồi hủy: Đang thực hiện, còn chờ 2.000, không hủy được yêu cầu', async () => {
    const { cancel } = singleLine()
    cancel()
    const request = await mockApi.getRequest(12)
    expect(request.status_label).toBe('Đang thực hiện')
    expect(request.actions.can_cancel).toBe(false)
    expect(request.lines[0]).toMatchObject({ qty_received: '3000.000', qty_remaining: '2000.000' })
  })

  it('đơn về đủ 5.000 rồi hủy thì Hoàn thành', async () => {
    const { back, cancel } = singleLine()
    back.qty = 5000
    cancel()
    expect((await mockApi.getRequest(12)).status_label).toBe('Hoàn thành')
  })

  it('đơn hủy khi chưa nhận gì thì quay về Đã duyệt, chờ lên đơn', async () => {
    const { order, cancel } = singleLine()
    order.receipts = []
    cancel()
    const request = await mockApi.getRequest(12)
    expect(request.status_label).toBe('Đã duyệt, chờ lên đơn')
    expect(request.actions.can_cancel).toBe(true)
  })

  it('đơn đã đóng nhưng yêu cầu còn số chờ lên đơn thì chưa Hoàn thành', async () => {
    const { order } = singleLine()
    order.closed = true
    order.lines[0].qty_ordered = 4000
    expect((await mockApi.getRequest(12)).status_label).toBe('Đang thực hiện')
  })

  it('ô Duyệt ghi đúng khi bị trả lại, đã hủy và vừa duyệt', async () => {
    expect((await mockApi.getRequest(25)).approval_text).toBe('Bị trả lại')
    expect((await mockApi.getRequest(26)).approval_text).toBe('Đã hủy')
    await mockApi.decideRequest(23, 'approve', '')
    expect((await mockApi.getRequest(23)).approved_at).toBe('2026-12-26')
  })
})
