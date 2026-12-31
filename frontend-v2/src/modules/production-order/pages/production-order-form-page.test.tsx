import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, configure, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as OrderApi from '../api/production-order-api'

//  Trang tạo đơn dựng nhiều thẻ; lúc cả bộ bài chạy song song máy tải nặng thì lần vẽ đầu có khi quá 1 giây mặc định
//  của findBy (từng có bài đỏ như vậy). Nới thời gian chờ cho riêng tệp này.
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
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { ProductionOrderFormPage } from './production-order-form-page'

import { DATA_SOURCE } from '../api/data-source'
import { readAdditions } from '../additions/store'

//  Khu Đơn hàng đã nối máy chủ; bài này chạy trên kho mẫu nên đặt lại về dữ liệu mẫu (forceMockOrder).
DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'


const routes = appRoutes.production

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: routes.orderNew, element: <ProductionOrderFormPage /> },
      { path: '*', element: <p>trang khác</p> },
    ],
    { initialEntries: [url] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router }
}

/** Dải chữ của yêu cầu dưới từng dòng (đầu trang cũng ghi số yêu cầu nên phải lọc). */
const requestNotes = () => screen.queryAllByText('YCSX00022').filter((el) => el.tagName === 'B')
const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!

beforeEach(() => {
  resetMockDb()
  Object.values(toasts).forEach((fn) => fn.mockClear())
  state.perms = new Set(['production_order.read', 'production_order.create', 'production_order.write'])
})

describe('M6 trang tạo Đơn hàng sản xuất (dữ liệu mẫu)', () => {
  it('lên đơn từ hai dòng yêu cầu: điền sẵn nơi gia công, số đặt; đặt vượt thì nhắc vàng, lưu rồi sang chi tiết', async () => {
    const { router } = openPage(routes.orderNewFromLines([2201, 2202]))
    expect(await screen.findByText('Tạo Đơn hàng sản xuất mới')).toBeInTheDocument()
    expect(requestNotes()).toHaveLength(2)
    //  Đơn chưa lưu chưa có mã: ẩn hẳn ô Mã đơn hàng sản xuất (góp ý chủ dự án 29/12).
    expect(screen.queryByText('Mã đơn hàng sản xuất')).toBeNull()
    expect(screen.queryByText(/đơn nháp/)).toBeNull()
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

  it('trang tạo: thuế suất chỉ hiện với người xem được đơn giá', async () => {
    openPage(routes.orderNew)
    await screen.findByText('Kiểm tra NCC')
    expect(screen.queryByLabelText('Thuế suất gia công (%)')).toBeNull()
    cleanup()
    state.perms.add('production_price.read')
    openPage(routes.orderNew)
    expect(await screen.findByLabelText('Thuế suất gia công (%)')).toBeEnabled()
    expect(screen.getByText('Chọn nơi gia công thì máy điền sẵn')).toBeInTheDocument()
  })

  it('thuế suất điền sẵn theo nơi gia công, sửa được, lưu đơn thì giữ số đã sửa', async () => {
    state.perms.add('production_price.read')
    const processors = getMockDb().processors as { id: number; name: string; vat_rate?: string }[]
    processors.forEach((option) => (option.vat_rate = '0.08'))
    const { router } = openPage(routes.orderNewFromLines([2201, 2202]))
    const input = await screen.findByLabelText('Thuế suất gia công (%)')
    await waitFor(() => expect(input).toHaveValue('8'))
    fireEvent.change(input, { target: { value: '10' } })
    fireEvent.blur(input)
    expect(screen.getByText('Khác hồ sơ nơi gia công (8%)')).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(53)))
    expect(readAdditions().vat[53]).toBe(10)
    processors.forEach((option) => delete option.vat_rate)
  })

  it('bỏ một dòng trước khi lưu; còn một dòng thì không còn nút bỏ', async () => {
    openPage(routes.orderNewFromLines([2201, 2202]))
    fireEvent.click(await screen.findByRole('button', { name: 'Bỏ dòng 2' }))
    expect(requestNotes()).toHaveLength(1)
    expect(screen.queryByRole('button', { name: /Bỏ dòng/ })).toBeNull()
  })

  it('Nhân bản dòng (plan điều 58): dòng mới ngay dưới dòng gốc, không gắn yêu cầu, chọn lại mã được; lưu gửi request_line_id null', async () => {
    const { router } = openPage(routes.orderNewFromLines([2201, 2202]))
    fireEvent.click(await screen.findByRole('button', { name: 'Nhân bản dòng 1' }))
    //  Dòng 2 là bản sao của dòng 1: không có dải của yêu cầu, ô mã hàng chọn được và đang được trỏ vào.
    expect(requestNotes()).toHaveLength(2)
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

  it('đơn lập trực tiếp: thêm sản phẩm ngoài yêu cầu; lưu khi thiếu ô thì báo đỏ, không tạo đơn', async () => {
    openPage(routes.orderNew)
    fireEvent.click(await screen.findByRole('button', { name: 'Thêm sản phẩm ngoài yêu cầu' }))
    expect(screen.getByText('Lập trực tiếp')).toBeInTheDocument()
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

  it('đường dẫn có dòng đã hết số chờ: bỏ dòng đó, báo ở đầu biểu mẫu', async () => {
    openPage(routes.orderNewFromLines([2701, 2201]))
    expect(await screen.findByText('Đã bỏ 1 dòng không còn số chờ lên đơn.')).toBeInTheDocument()
    expect(requestNotes()).toHaveLength(1)
    expect(screen.queryByText('YCSX00027')).toBeNull()
  })

  it('gõ thùng ra chai, gõ chai ra thùng; nơi gia công khác nơi đề xuất thì dải dưới dòng ghi rõ', async () => {
    openPage(routes.orderNewFromLines([2201]))
    const box = async (name: string) => (await screen.findByRole('textbox', { name })) as HTMLInputElement
    const typeIn = (input: HTMLElement, value: string) => {
      fireEvent.focus(input)
      fireEvent.change(input, { target: { value } })
      fireEvent.blur(input)
    }
    typeIn(await box('Quy cách thùng dòng 1'), '20')
    typeIn(await box('Số thùng dòng 1'), '3')
    expect(await box('Số đặt dòng 1')).toHaveValue('60')
    typeIn(await box('Số đặt dòng 1'), '50')
    expect(await box('Số thùng dòng 1')).toHaveValue('2,5')
    expect(screen.getByText('2 thùng lẻ 10')).toBeInTheDocument()
  })

  it('Gửi duyệt ngay ở trang tạo: lưu rồi gửi, sang chi tiết', async () => {
    const { router } = openPage(routes.orderNewFromLines([2201]))
    fireEvent.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
    await waitFor(() => expect(router.state.location.pathname).toBe(routes.orderDetail(53)))
    expect(order(53).approval_state).toBe(2)
    expect(toasts.success).toHaveBeenCalledWith('Đã gửi duyệt DHSX00053')
  })

  it('Gửi duyệt mà còn ô sai: không tạo đơn, không gửi', async () => {
    openPage(routes.orderNew)
    fireEvent.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
    expect(toasts.error).toHaveBeenCalled()
    expect(getMockDb().orders).toHaveLength(22)
  })

  it('Thêm từ yêu cầu đang chờ: không hiện lại dòng đã có, thêm xong điền sẵn số còn chờ, dòng trống bị bỏ', async () => {
    openPage(routes.orderNew)
    fireEvent.click(await screen.findByRole('button', { name: 'Thêm từ yêu cầu đang chờ' }))
    const dialog = await screen.findByRole('dialog')
    const boxes = await within(dialog).findAllByRole('checkbox')
    const label = boxes[0].getAttribute('aria-label')!
    fireEvent.click(boxes[0])
    fireEvent.click(within(dialog).getByRole('button', { name: 'Thêm 1 dòng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(screen.getByText('Danh sách sản phẩm (1 dòng)')).toBeInTheDocument()
    expect((screen.getByRole('textbox', { name: 'Số đặt dòng 1' }) as HTMLInputElement).value).not.toBe('')

    fireEvent.click(screen.getByRole('button', { name: 'Thêm từ yêu cầu đang chờ' }))
    const again = await screen.findByRole('dialog')
    await waitFor(() => expect(within(again).queryAllByRole('checkbox')).toHaveLength(boxes.length - 1))
    expect(within(again).queryByRole('checkbox', { name: label })).toBeNull()
  })
})
