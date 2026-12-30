import { onlineManager, QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { configure, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as OrderApi from '../api/production-order-api'

//  Trang sửa đơn dựng nhiều thẻ; lúc cả bộ bài chạy song song máy tải nặng thì lần vẽ đầu có khi quá 1 giây mặc định
//  của findBy (bài khóa nút Bỏ dòng từng đỏ như vậy). Nới thời gian chờ cho riêng tệp này.
configure({ asyncUtilTimeout: 5000 })

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: vi.fn(async () => true) }))

const state = vi.hoisted(() => ({ perms: new Set<string>() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`), canAccess: () => true }),
}))

const apiSpy = vi.hoisted(() => ({ save: vi.fn(), prefill: vi.fn() }))
vi.mock('../api/production-order-api', async (importOriginal) => {
  const original = await importOriginal<typeof OrderApi>()
  apiSpy.save.mockImplementation(original.saveProductionOrder)
  apiSpy.prefill.mockImplementation(original.getOrderPrefill)
  return { ...original, saveProductionOrder: apiSpy.save, getOrderPrefill: apiSpy.prefill }
})

import { appRoutes } from '@/shared/constants/app-routes'
import { OFFLINE_SAVE_TOAST_ID } from '@/core/api'
import { OFFLINE_MESSAGE } from '../hooks/use-save-mutation'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderFormPage } from './production-order-form-page'

import { DATA_SOURCE } from '../api/data-source'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


const routes = appRoutes.production

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: routes.orderNew, element: <ProductionOrderFormPage /> },
      { path: `${routes.orders}/:id/edit`, element: <ProductionOrderFormPage /> },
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

const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!

beforeEach(() => {
  resetMockDb()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  state.perms = new Set(['production_order.read', 'production_order.create', 'production_order.write'])
})

//  Lỗi axios khi không tới được máy chủ: không có `response`.
const OFFLINE_ERROR = Object.assign(new Error('Network Error'), { isAxiosError: true, response: undefined })

describe('M6 trang tạo, sửa Đơn hàng sản xuất (dữ liệu mẫu)', () => {
  it('lên đơn từ hai dòng yêu cầu: điền sẵn nơi gia công, số đặt; đặt vượt thì nhắc vàng, lưu rồi sang chi tiết', async () => {
    const { router } = openPage(routes.orderNewFromLines([2201, 2202]))
    expect(await screen.findByText('Tạo Đơn hàng sản xuất mới')).toBeInTheDocument()
    expect(screen.getAllByText('YCSX00022')).toHaveLength(2)
    expect(screen.getByText('— (đơn nháp)')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Thêm SP/ })).toBeNull()
    expect(screen.getByRole('combobox', { name: 'Nơi gia công' })).not.toHaveTextContent('Chọn nơi gia công')

    const qty = screen.getByRole('textbox', { name: 'Số đặt dòng 1' })
    fireEvent.focus(qty)
    fireEvent.change(qty, { target: { value: '999999' } })
    fireEvent.blur(qty)
    expect(await screen.findByText(/^Đặt 999\.999, yêu cầu còn chờ/)).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(53)))
    expect(toasts.success).toHaveBeenCalledWith('Đã tạo đơn DHSX00053')
    expect(toasts.warning).toHaveBeenCalledWith(expect.stringMatching(/^HH-C: đặt 999\.999, còn chờ/))
    expect(order(53).lines.map((line) => [line.request_line_id, line.qty_ordered])).toEqual([
      [2201, 999999],
      [2202, 720],
    ])
  })

  it('bỏ một dòng trước khi lưu; còn một dòng thì không còn nút bỏ', async () => {
    openPage(routes.orderNewFromLines([2201, 2202]))
    fireEvent.click(await screen.findByRole('button', { name: 'Bỏ dòng 2' }))
    expect(screen.getAllByText('YCSX00022')).toHaveLength(1)
    expect(screen.queryByRole('button', { name: /Bỏ dòng/ })).toBeNull()
  })

  it('Nhân bản dòng (plan điều 58): dòng mới ngay dưới dòng gốc, không gắn yêu cầu, chọn lại mã được; lưu gửi request_line_id null', async () => {
    const { router } = openPage(routes.orderNewFromLines([2201, 2202]))
    fireEvent.click(await screen.findByRole('button', { name: 'Nhân bản dòng 1' }))
    //  Dòng 2 là bản sao của dòng 1: cột Từ yêu cầu ghi không, ô mã hàng chọn được và đang được trỏ vào.
    expect(screen.getAllByText('YCSX00022')).toHaveLength(2)
    expect(screen.getAllByText('không')).toHaveLength(1)
    const pick = screen.getByRole('combobox', { name: 'Mã hàng dòng 2' })
    await waitFor(() => expect(pick).toHaveFocus())
    expect(screen.getByRole('textbox', { name: 'Số đặt dòng 2' })).toHaveValue(
      (screen.getByRole('textbox', { name: 'Số đặt dòng 1' }) as HTMLInputElement).value,
    )

    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(53)))
    const sent = apiSpy.save.mock.calls.at(-1)![1] as { lines: { request_line_id: number | null }[] }
    expect(sent.lines.map((line) => line.request_line_id)).toEqual([2201, null, 2202])
  })

  it('Nhân bản dòng: nhắc vàng số đặt chép ở dòng mới, sửa số thì hết nhắc; không chặn lưu', async () => {
    const { router } = openPage(routes.orderNewFromLines([2201, 2202]))
    fireEvent.click(await screen.findByRole('button', { name: 'Nhân bản dòng 1' }))
    const hint = 'Số đặt chép từ dòng trên, kiểm lại'
    expect(screen.getAllByText(hint)).toHaveLength(1)
    const second = screen.getByRole('textbox', { name: 'Số đặt dòng 2' })
    expect(second.closest('td')).toContainElement(screen.getByText(hint))

    fireEvent.focus(second)
    fireEvent.change(second, { target: { value: '5' } })
    fireEvent.blur(second)
    await waitFor(() => expect(screen.queryByText(hint)).toBeNull())

    fireEvent.click(screen.getByRole('button', { name: 'Nhân bản dòng 2' }))
    expect(await screen.findByText(hint)).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(53)))
  })

  it('đường dẫn không còn dòng nào: hướng dẫn quay về thẻ Chờ lên đơn', async () => {
    const { router } = openPage(`${routes.orderNew}?lines=999999`)
    expect(await screen.findByText('Chưa chọn dòng nào để lên đơn')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Về thẻ Chờ lên đơn' }))
    await waitFor(() => expect(router.state.location.search).toBe('?view=waiting'))
  })

  it('đơn không từ yêu cầu: có Thêm SP, cột Từ yêu cầu ghi không; lưu khi thiếu ô thì báo đỏ, không tạo đơn', async () => {
    openPage(routes.orderNew)
    fireEvent.click(await screen.findByRole('button', { name: /Thêm SP/ }))
    expect(screen.getAllByText('không')).toHaveLength(2)
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    expect(toasts.error).toHaveBeenCalledWith('Còn ô bắt buộc chưa điền đúng, xem các ô báo đỏ')
    const errorText = (text: string) => screen.getAllByText(text).filter((el) => el.tagName === 'P')
    expect(errorText('Chọn công ty')).toHaveLength(1)
    expect(errorText('Chọn nơi gia công')).toHaveLength(1)
    expect(errorText('Chọn mã hàng')).toHaveLength(2)
    expect(getMockDb().orders).toHaveLength(22)
  })

  it('không có quyền tạo đơn thì không vào được trang tạo', async () => {
    state.perms = new Set(['production_order.read'])
    openPage(routes.orderNewFromLines([2701]))
    expect(await screen.findByText('Không có quyền lập đơn')).toBeInTheDocument()
  })

  it('sửa đơn bị trả lại: đổi nơi gia công hiện câu duyệt lại từ đầu, lưu xong báo và đưa nhánh về chưa duyệt', async () => {
    order(50).approval_state = 4
    const { router, user } = openPage(routes.orderEdit(50))
    expect(await screen.findByText('Sửa DHSX00050')).toBeInTheDocument()
    expect(screen.queryByText(/bảy bộ phận sẽ duyệt lại từ đầu/)).toBeNull()

    await user.click(screen.getByRole('combobox', { name: 'Nơi gia công' }))
    await user.click(await screen.findByRole('button', { name: /Nơi gia công 3/ }))
    expect(screen.getByRole('status')).toHaveTextContent('bảy bộ phận sẽ duyệt lại từ đầu')

    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(50)))
    expect(toasts.info).toHaveBeenCalledWith(expect.stringMatching(/duyệt lại từ đầu/))
    expect(order(50).processor_id).toBe(3)
  })

  it('mất mạng: bấm Lưu đơn báo ngay chưa lưu được, nút không xoay mãi, vẫn ở trang sửa', async () => {
    apiSpy.save.mockRejectedValueOnce(OFFLINE_ERROR)
    try {
      const { router } = openPage(routes.orderEdit(52))
      expect(await screen.findByText('Sửa DHSX00052')).toBeInTheDocument()
      onlineManager.setOnline(false)
      fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
      await waitFor(() => expect(toasts.error).toHaveBeenCalledWith(OFFLINE_MESSAGE, { id: OFFLINE_SAVE_TOAST_ID }))
      expect(router.state.location.pathname).toBe(routes.orderEdit(52))
      await waitFor(() => expect(screen.getByRole('button', { name: 'Lưu' })).toBeEnabled())
    } finally {
      onlineManager.setOnline(true)
    }
  })

  it('đơn tự do đang sửa vẫn có Thêm SP; đơn đã duyệt thì không sửa cả đơn', async () => {
    openPage(routes.orderEdit(52))
    expect(await screen.findByText('Sửa DHSX00052')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Thêm SP/ })).toBeInTheDocument()
  })

  it('đơn đã duyệt: báo không sửa được, chỉ nút về chi tiết', async () => {
    openPage(routes.orderEdit(31))
    expect(await screen.findByText('Không sửa được DHSX00031')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Lưu' })).toBeNull()
  })

  it('dòng đã có lần nhập: nút bỏ dòng bị khóa', async () => {
    const target = order(31)
    target.approval_state = 4
    target.lines.push({ ...target.lines[0], id: 3102, line_no: 2, request_line_id: null, product_id: 2 })
    openPage(routes.orderEdit(31))
    const table = await screen.findByText('Danh sách sản phẩm (2 dòng)')
    expect(table).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Bỏ dòng 1' })).toBeDisabled()
    expect(within(document.body).getByRole('button', { name: 'Bỏ dòng 2' })).toBeEnabled()
  })

  it('lỗi theo ô của máy chủ (dòng đếm từ 1) tô đúng dòng, lỗi phạm vi dòng yêu cầu hiện ở ô mã hàng', async () => {
    const serverError = {
      response: {
        status: 400,
        data: {
          error: {
            code: 'validation_error',
            message: 'Dòng 1: số đặt phải lớn hơn 0 (và 1 lỗi khác)',
            details: {
              errors: [
                { field: 'lines[1].qty_ordered', message: 'Dòng 1: số đặt phải lớn hơn 0' },
                { field: 'lines[2].request_line_id', message: 'Dòng 2: dòng yêu cầu ngoài phạm vi của bạn' },
              ],
            },
          },
        },
      },
    }
    apiSpy.save.mockRejectedValueOnce(serverError)
    openPage(routes.orderNewFromLines([2201, 2202]))
    fireEvent.click(await screen.findByRole('button', { name: 'Lưu' }))
    const first = await screen.findByText('Dòng 1: số đặt phải lớn hơn 0')
    expect(first.closest('tr')).toContainElement(screen.getByRole('textbox', { name: 'Số đặt dòng 1' }))
    const second = screen.getByText('Dòng 2: dòng yêu cầu ngoài phạm vi của bạn')
    expect(second.closest('tr')).toContainElement(screen.getByRole('textbox', { name: 'Số đặt dòng 2' }))
  })

  it('lỗi mạng khi điền sẵn: báo không tải được và cho thử lại, không báo nhầm chưa chọn dòng', async () => {
    apiSpy.prefill.mockRejectedValueOnce(new Error('Network Error'))
    openPage(routes.orderNewFromLines([2201]))
    expect(await screen.findByText('Không tải được các dòng yêu cầu')).toBeInTheDocument()
    expect(screen.queryByText('Chưa chọn dòng nào để lên đơn')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }))
    expect(await screen.findByText('Tạo Đơn hàng sản xuất mới')).toBeInTheDocument()
  })

  it('sửa đơn: bỏ một dòng từ yêu cầu rồi Lưu vẫn chuyển sang chi tiết (Agent 6 ráp thử, lỗi 1)', async () => {
    const { router } = openPage(routes.orderEdit(50))
    fireEvent.click(await screen.findByRole('button', { name: 'Bỏ dòng 2' }))
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(50)))
    expect(order(50).lines).toHaveLength(1)
  })

  it('đường dẫn có dòng đã hết số chờ: bỏ dòng đó, báo ở đầu biểu mẫu', async () => {
    openPage(routes.orderNewFromLines([2701, 2201]))
    expect(await screen.findByText('Đã bỏ 1 dòng không còn số chờ lên đơn.')).toBeInTheDocument()
    expect(screen.getAllByText('YCSX00022')).toHaveLength(1)
    expect(screen.queryByText('YCSX00027')).toBeNull()
  })

  it('T38 ca d: đơn chưa gửi duyệt lần nào đổi nơi gia công thì không có câu duyệt lại; nút Hủy đứng trước Lưu', async () => {
    const { user } = openPage(routes.orderEdit(50))
    expect(await screen.findByText('Sửa DHSX00050')).toBeInTheDocument()
    await user.click(screen.getByRole('combobox', { name: 'Nơi gia công' }))
    await user.click(await screen.findByRole('button', { name: /Nơi gia công 3/ }))
    expect(screen.queryByText(/bảy bộ phận sẽ duyệt lại từ đầu/)).toBeNull()
    const cancel = screen.getByRole('button', { name: 'Hủy' })
    const save = screen.getByRole('button', { name: 'Lưu' })
    expect(cancel.compareDocumentPosition(save) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  })
})
