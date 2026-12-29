import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, configure, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as OrderApi from '../api/production-order-api'

configure({ asyncUtilTimeout: 5000 })

const toasts = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() }))
vi.mock('sonner', () => ({ toast: toasts }))
const confirmMock = vi.hoisted(() => vi.fn(async () => true))
vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: confirmMock }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

const api = vi.hoisted(() => ({
  calls: [] as string[],
  save: vi.fn(),
  submit: vi.fn(),
  realSave: undefined as undefined | ((...args: unknown[]) => unknown),
}))
vi.mock('../api/production-order-api', async (importOriginal) => {
  const original = await importOriginal<typeof OrderApi>()
  api.realSave = original.saveProductionOrder as (...args: unknown[]) => unknown
  api.submit.mockImplementation((id: number) => {
    api.calls.push('submit')
    return original.submitProductionOrder(id)
  })
  return { ...original, saveProductionOrder: api.save, submitProductionOrder: api.submit }
})

import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { DATA_SOURCE } from '../api/data-source'
import { getMockDb, resetMockDb } from '../mock/mock-db'
import { productionOrderRoutes } from '../nav'
import { ProductionOrderDetailPage } from './production-order-detail-page'

DATA_SOURCE.order = 'mock'
DATA_SOURCE.approval = 'mock'
DATA_SOURCE.receipt = 'mock'

const routes = appRoutes.production
const order = (id: number) => getMockDb().orders.find((row) => row.id === id)!

function openPage(url: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  const edit = productionOrderRoutes.find((route) => route.path === `${routes.orders}/:id/edit`)!
  const router = createMemoryRouter(
    [
      { path: `${routes.orders}/:id`, element: <ProductionOrderDetailPage /> },
      { ...edit, HydrateFallback: () => null },
      { path: '*', element: <p>trang khác</p> },
    ],
    { initialEntries: [url] },
  )
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, client, user: userEvent.setup() }
}

function type(input: HTMLElement, value: string) {
  fireEvent.focus(input)
  fireEvent.change(input, { target: { value } })
  fireEvent.blur(input)
}
const saveButton = () => screen.getByRole('button', { name: 'Lưu' })
const qtyBox = (line: number) => screen.findByRole('textbox', { name: `Số đặt dòng ${line}` })

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  api.calls.length = 0
  api.save.mockClear()
  api.save.mockImplementation(async (...args: unknown[]) => {
    api.calls.push('save')
    return api.realSave!(...args)
  })
  Object.values(toasts).forEach((fn) => fn.mockClear())
  confirmMock.mockReset().mockResolvedValue(true)
})

describe('Sửa thẳng đơn nháp trên trang chi tiết (plan điều 60)', () => {
  it('mở ra là sửa được ngay, không có nút Sửa; chưa đổi gì thì Lưu mờ và bấm không gọi máy chủ', async () => {
    openPage(routes.orderDetail(50))
    expect(await qtyBox(1)).toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Công ty' })).toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Nơi gia công' })).toBeInTheDocument()
    expect(screen.getByRole('textbox', { name: 'Ghi chú' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Sửa' })).toBeNull()
    expect(saveButton()).toHaveAttribute('aria-disabled', 'true')
    fireEvent.click(saveButton())
    expect(api.save).not.toHaveBeenCalled()
  })

  it('đường sửa cũ mở thẳng trang chi tiết', async () => {
    const { router } = openPage(routes.orderEdit(50))
    expect(await screen.findByRole('heading', { name: 'DHSX00050' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe(routes.orderDetail(50))
  })

  it('đổi số đặt, ngày dự kiến, ghi chú NCC: chưa ghi gì tới khi bấm Lưu, bấm một lần là lưu cả ba, ở lại trang', async () => {
    const { router } = openPage(routes.orderDetail(50))
    type(await qtyBox(1), '1234')
    type(screen.getByRole('textbox', { name: 'Ngày dự kiến NCC có hàng' }), '30/12/2026')
    type(screen.getByRole('textbox', { name: 'Ghi chú NCC' }), 'giao buổi sáng')
    expect(order(50).processor_note).not.toBe('giao buổi sáng')
    expect(order(50).expected_date).toBeNull()
    expect(saveButton()).toHaveAttribute('aria-disabled', 'false')

    fireEvent.click(saveButton())
    await waitFor(() => expect(order(50).lines[0].qty_ordered).toBe(1234))
    expect(order(50).expected_date).toBe('2026-12-30')
    expect(order(50).processor_note).toBe('giao buổi sáng')
    expect(router.state.location.pathname).toBe(routes.orderDetail(50))
    await waitFor(() => expect(saveButton()).toHaveAttribute('aria-disabled', 'true'))
    expect(await qtyBox(1)).toHaveValue('1.234')
  })

  it('không đụng ngày và ô chữ thì chỉ gửi đường lưu cả đơn', async () => {
    order(50).processor_note = 'chữ người khác ghi'
    openPage(routes.orderDetail(50))
    type(await qtyBox(1), '77')
    order(50).processor_note = 'chữ mới hơn'
    fireEvent.click(saveButton())
    await waitFor(() => expect(order(50).lines[0].qty_ordered).toBe(77))
    expect(order(50).processor_note).toBe('chữ mới hơn')
  })

  it('Gửi duyệt khi còn thay đổi: lưu trước rồi gửi', async () => {
    openPage(routes.orderDetail(50))
    type(await qtyBox(1), '4321')
    fireEvent.click(screen.getByRole('button', { name: 'Gửi duyệt' }))
    await waitFor(() => expect(order(50).approval_state).toBe(2))
    expect(api.calls).toEqual(['save', 'submit'])
    expect(order(50).lines[0].qty_ordered).toBe(4321)
    //  Đơn đang duyệt: hết sửa thẳng, không còn nút Lưu.
    await waitFor(() => expect(screen.queryByRole('button', { name: 'Lưu' })).toBeNull())
    expect(screen.queryByRole('textbox', { name: 'Số đặt dòng 1' })).toBeNull()
  })

  it('Gửi duyệt khi ô còn sai: báo đỏ, không lưu, không gửi, giữ nguyên chữ', async () => {
    openPage(routes.orderDetail(50))
    type(await qtyBox(1), '0')
    fireEvent.click(screen.getByRole('button', { name: 'Gửi duyệt' }))
    expect(await screen.findByText('Số đặt phải lớn hơn 0')).toBeInTheDocument()
    expect(api.calls).toEqual([])
    expect(order(50).approval_state).toBe(1)
  })

  it('máy chủ từ chối lưu: không gửi duyệt, tô đúng ô, chữ đang gõ còn nguyên', async () => {
    api.save.mockRejectedValueOnce({
      response: { status: 400, data: { error: { details: { errors: [{ field: 'lines[1].qty_ordered', message: 'Số này quá lớn' }] } } } },
    })
    openPage(routes.orderDetail(50))
    type(await qtyBox(1), '99999')
    fireEvent.click(screen.getByRole('button', { name: 'Gửi duyệt' }))
    expect(await screen.findByText('Số này quá lớn')).toBeInTheDocument()
    expect(api.calls).not.toContain('submit')
    expect(await qtyBox(1)).toHaveValue('99.999')
  })

  it('gõ ngày không có thật thì không lưu được', async () => {
    openPage(routes.orderDetail(50))
    await qtyBox(1)
    type(screen.getByRole('textbox', { name: 'Ngày dự kiến NCC có hàng' }), '45/12')
    fireEvent.click(saveButton())
    expect(toasts.error).toHaveBeenCalledWith('Còn ô bắt buộc chưa điền đúng, xem các ô báo đỏ')
    expect(api.save).not.toHaveBeenCalled()
  })

  it('còn thay đổi chưa lưu: rời trang thì hỏi, chọn Ở lại thì chữ còn nguyên; lưu xong thì đi thẳng', async () => {
    confirmMock.mockResolvedValue(false)
    const { router } = openPage(routes.orderDetail(50))
    type(await qtyBox(1), '88')
    void router.navigate('/khac')
    await waitFor(() => expect(confirmMock).toHaveBeenCalledTimes(1))
    expect(router.state.location.pathname).toBe(routes.orderDetail(50))
    expect(await qtyBox(1)).toHaveValue('88')

    fireEvent.click(saveButton())
    await waitFor(() => expect(saveButton()).toHaveAttribute('aria-disabled', 'true'))
    void router.navigate('/khac')
    await waitFor(() => expect(router.state.location.pathname).toBe('/khac'))
    expect(confirmMock).toHaveBeenCalledTimes(1)
  })

  it('còn thay đổi chưa lưu thì khóa Nhân bản, In, Đổi trạng thái', async () => {
    openPage(routes.orderDetail(50))
    const input = await qtyBox(1)
    for (const name of ['Nhân bản', 'In', 'Đổi trạng thái']) expect(screen.getByRole('button', { name })).toBeEnabled()
    type(input, '88')
    for (const name of ['Nhân bản', 'In', 'Đổi trạng thái', 'Tách đơn']) {
      expect(screen.getByRole('button', { name })).toBeDisabled()
    }
  })

  it('tải lại đơn trong lúc đang gõ không đè lên chữ đang gõ', async () => {
    const { client } = openPage(routes.orderDetail(50))
    type(await qtyBox(1), '66')
    order(50).lines[1].qty_ordered = 5
    await client.invalidateQueries({ queryKey: queryKeys.productionOrder.all })
    expect(await qtyBox(1)).toHaveValue('66')
  })

  it('người khác gửi duyệt trong lúc đang gõ: báo thay đổi không ghi được, trang về chế độ xem', async () => {
    const { client } = openPage(routes.orderDetail(50))
    type(await qtyBox(1), '66')
    order(50).approval_state = 2
    await client.invalidateQueries({ queryKey: queryKeys.productionOrder.all })
    await waitFor(() => expect(toasts.warning).toHaveBeenCalledWith(expect.stringMatching(/không ghi được nữa/)))
    expect(screen.queryByRole('textbox', { name: 'Số đặt dòng 1' })).toBeNull()
  })

  it('bị trả lại: đổi nơi gia công hiện câu duyệt lại từ đầu, lưu xong đưa nhánh về chưa duyệt', async () => {
    order(50).approval_state = 4
    const { user } = openPage(routes.orderDetail(50))
    await qtyBox(1)
    expect(screen.queryByText(/bảy bộ phận sẽ duyệt lại từ đầu/)).toBeNull()
    await user.click(screen.getByRole('combobox', { name: 'Nơi gia công' }))
    await user.click(await screen.findByRole('button', { name: /Nơi gia công 3/ }))
    expect(screen.getByText(/bảy bộ phận sẽ duyệt lại từ đầu/)).toBeInTheDocument()
    fireEvent.click(saveButton())
    await waitFor(() => expect(order(50).processor_id).toBe(3))
    expect(toasts.info).toHaveBeenCalledWith(expect.stringMatching(/duyệt lại từ đầu/))
  })

  it('đơn chưa gửi lần nào đổi nơi gia công thì không có câu duyệt lại (T38 ca d)', async () => {
    const { user } = openPage(routes.orderDetail(50))
    await qtyBox(1)
    await user.click(screen.getByRole('combobox', { name: 'Nơi gia công' }))
    await user.click(await screen.findByRole('button', { name: /Nơi gia công 3/ }))
    expect(screen.queryByText(/bảy bộ phận sẽ duyệt lại từ đầu/)).toBeNull()
  })

  it('bỏ dòng đã lưu: hỏi trước, Giữ lại thì dòng còn; đồng ý rồi Lưu mới bỏ hẳn (L28)', async () => {
    confirmMock.mockResolvedValueOnce(false)
    openPage(routes.orderDetail(50))
    fireEvent.click(await screen.findByRole('button', { name: 'Bỏ dòng 2' }))
    await waitFor(() => expect(confirmMock).toHaveBeenCalledTimes(1))
    expect(screen.getByRole('button', { name: 'Bỏ dòng 2' })).toBeInTheDocument()

    fireEvent.click(screen.getByRole('button', { name: 'Bỏ dòng 2' }))
    await waitFor(() => expect(screen.queryByRole('button', { name: /Bỏ dòng/ })).toBeNull())
    expect(order(50).lines).toHaveLength(2)
    fireEvent.click(saveButton())
    await waitFor(() => expect(order(50).lines).toHaveLength(1))
  })

  it('đơn tự do: Thêm SP, dòng chưa lưu thì nút chi tiết khóa', async () => {
    openPage(routes.orderDetail(52))
    fireEvent.click(await screen.findByRole('button', { name: /Thêm SP/ }))
    expect(screen.getByRole('button', { name: /Lưu đơn rồi mới mở được chi tiết dòng/ })).toBeDisabled()
    //  Dòng mới chưa lưu: bỏ luôn, không hỏi (L28).
    const count = screen.getAllByRole('button', { name: /^Bỏ dòng/ }).length
    fireEvent.click(screen.getByRole('button', { name: `Bỏ dòng ${count}` }))
    expect(screen.queryByRole('button', { name: `Bỏ dòng ${count}` })).toBeNull()
    expect(confirmMock).not.toHaveBeenCalled()
  })

  it('dòng đã có lần nhập: nút bỏ dòng bị khóa', async () => {
    const target = order(31)
    target.approval_state = 4
    target.lines.push({ ...target.lines[0], id: 3102, line_no: 2, request_line_id: null, product_id: 2 })
    openPage(routes.orderDetail(31))
    expect(await screen.findByRole('button', { name: 'Bỏ dòng 1' })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Bỏ dòng 2' })).toBeEnabled()
  })
})

describe('Hai người cùng sửa một đơn nháp (L25)', () => {
  const stale = { response: { status: 409, data: { error: { code: 'stale_document', message: 'Phiếu vừa có người sửa' } } } }

  it('máy chủ báo bản cũ: hiện dải báo, giữ chữ đang gõ; Tải lại thì lấy bản mới', async () => {
    openPage(routes.orderDetail(50))
    type(await qtyBox(1), '321')
    api.save.mockRejectedValueOnce(stale)
    order(50).lines[0].qty_ordered = 900
    fireEvent.click(saveButton())
    expect(await screen.findByText(/vừa có người khác sửa/)).toBeInTheDocument()
    expect(await qtyBox(1)).toHaveValue('321')
    fireEvent.click(screen.getByRole('button', { name: 'Tải lại' }))
    await waitFor(async () => expect(await qtyBox(1)).toHaveValue('900'))
    expect(screen.queryByText(/vừa có người khác sửa/)).toBeNull()
    expect(saveButton()).toHaveAttribute('aria-disabled', 'true')
  })

  it('409 khác (đơn đã gửi duyệt) thì không hiện dải bản cũ', async () => {
    openPage(routes.orderDetail(50))
    type(await qtyBox(1), '321')
    api.save.mockRejectedValueOnce({ response: { status: 409, data: { error: { code: 'conflict' } } } })
    fireEvent.click(saveButton())
    await waitFor(() => expect(api.save).toHaveBeenCalled())
    expect(screen.queryByText(/vừa có người khác sửa/)).toBeNull()
  })

  it('mốc gửi kèm: chỉ mốc nhảy (vừa ghi lần nhập kho) thì gửi mốc mới; nội dung đổi thì giữ mốc cũ', async () => {
    const { client } = openPage(routes.orderDetail(50))
    const key = queryKeys.productionOrder.detail(50)
    await qtyBox(1)
    //  Bộ đệm báo cho trang ở nhịp sau, nên đợi một nhịp cho trang vẽ lại.
    const put = (patch: object) =>
      act(async () => {
        client.setQueryData(key, (now: object | undefined) => ({ ...now, ...patch }))
        await new Promise((resolve) => setTimeout(resolve, 20))
      })
    await put({ updated_at: 't1' })
    type(await qtyBox(1), '321')
    await put({ updated_at: 't2' })
    api.save.mockRejectedValue(stale)
    fireEvent.click(saveButton())
    await waitFor(() => expect(api.save.mock.calls.at(-1)![1]).toMatchObject({ updated_at: 't2' }))
    await put({ updated_at: 't3', note: 'người khác sửa ghi chú' })
    await screen.findByText(/vừa có người khác sửa/)
    fireEvent.click(saveButton())
    await waitFor(() => expect(api.save.mock.calls.at(-1)![1]).toMatchObject({ updated_at: 't1' }))
  })
})

describe('Popup dòng của đơn nháp', () => {
  const openLine = async (line: number) => {
    fireEvent.click(await screen.findByRole('button', { name: new RegExp(`Chi tiết & nhập kho .* dòng ${line}`) }))
    const dialog = await screen.findByRole('dialog')
    await within(dialog).findByText(new RegExp(`^Dòng ${line}: `))
    return dialog
  }

  it('số đặt sửa trong popup đổi luôn ở bảng, chỉ lưu khi bấm Lưu của trang; số gõ dở ở bảng cũng hiện trong popup', async () => {
    openPage(routes.orderDetail(50))
    type(await qtyBox(1), '111')
    const before = order(50).lines[0].qty_ordered
    const dialog = await openLine(1)
    const input = within(dialog).getByRole('textbox', { name: 'SL đặt' })
    expect(input).toHaveValue('111')
    type(input, '222')
    type(within(dialog).getByRole('textbox', { name: 'SL mẫu Lab' }), '3')
    fireEvent.click(within(dialog).getByRole('button', { name: 'Đóng' }))
    await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull())
    expect(screen.queryByRole('alertdialog')).toBeNull()
    expect(await qtyBox(1)).toHaveValue('222')
    expect(order(50).lines[0].qty_ordered).toBe(before)

    fireEvent.click(saveButton())
    await waitFor(() => expect(order(50).lines[0].qty_ordered).toBe(222))
    expect(order(50).lines[0].qty_sample).toBe(3)
  })

  it('bốn nhóm có tiêu đề; ô lấy từ danh mục là chữ thường, ô trống ghi Chưa ghi', async () => {
    openPage(routes.orderDetail(52))
    const dialog = await openLine(1)
    for (const name of ['Số lượng đặt', 'Tiến độ', 'Từ yêu cầu của Kinh doanh', 'Lấy từ danh mục sản phẩm']) {
      expect(within(dialog).getByRole('region', { name })).toBeInTheDocument()
    }
    const catalog = within(dialog).getByRole('region', { name: 'Lấy từ danh mục sản phẩm' })
    expect(catalog.querySelector('.bg-locked, input')).toBeNull()
    const source = within(dialog).getByRole('region', { name: 'Từ yêu cầu của Kinh doanh' })
    expect(within(source).getByText('Không từ yêu cầu')).toBeInTheDocument()
    expect(within(source).getAllByText('Chưa ghi').length).toBeGreaterThan(0)
  })
})

describe('Nút mở dòng ở chế độ xem', () => {
  it('đơn đủ duyệt còn sửa được số đặt: cây viết; đơn đã đóng: con mắt', async () => {
    openPage(routes.orderDetail(31))
    const pen = await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ })
    expect(pen.querySelector('.lucide-pencil')).not.toBeNull()
  })

  it('đơn đã đóng: hình con mắt', async () => {
    const closed = getMockDb().orders.find((row) => row.closed)!
    openPage(routes.orderDetail(closed.id))
    const eye = await screen.findByRole('button', { name: /Chi tiết & nhập kho .* dòng 1/ })
    expect(eye.querySelector('.lucide-eye')).not.toBeNull()
  })
})
