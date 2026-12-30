import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, expect, it, vi } from 'vitest'

const { toast } = vi.hoisted(() => ({ toast: { error: vi.fn(), success: vi.fn(), warning: vi.fn(), info: vi.fn() } }))
vi.mock('sonner', () => ({ toast }))
//  Bài kiểm trang chạy trên kho mẫu, không theo công tắc chung.
vi.mock('../api/data-source', () => ({ isMock: () => true }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { productionRequestApi } from '../api/production-request-api'
import { resetMockDb } from '../mock/mock-db'
import { ProductionRequestDetailPage } from './production-request-detail-page'
import { ProductionRequestFormPage } from './production-request-form-page'

const routes = appRoutes.production
const NO_FLOW = { code: 'no_flow', message: 'Chưa khai luồng duyệt cho Yêu cầu sản xuất nên yêu cầu chưa được gửi.' }

function openPage(url: string) {
  const router = createMemoryRouter(
    [
      { path: routes.requestNew, element: <ProductionRequestFormPage /> },
      { path: `${routes.requests}/:id/edit`, element: <ProductionRequestFormPage /> },
      { path: `${routes.requests}/:id`, element: <ProductionRequestDetailPage /> },
    ],
    { initialEntries: [url] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return userEvent.setup()
}

beforeEach(() => {
  resetMockDb()
  localStorage.clear()
  vi.restoreAllMocks()
  vi.clearAllMocks()
})

it('lỗi máy chủ đếm dòng từ 1: lines[2] tô đúng dòng thứ hai', async () => {
  vi.spyOn(productionRequestApi, 'save').mockRejectedValue({
    response: {
      status: 400,
      data: {
        error: {
          code: 'validation_error',
          message: 'x',
          details: { errors: [{ field: 'lines[2].product_id', message: 'Dòng 2: mã hàng không có trong danh mục' }] },
        },
      },
    },
  })
  const user = openPage(routes.requestEdit(24))
  await user.click(await screen.findByRole('button', { name: 'Lưu' }))
  const message = await screen.findByText('Dòng 2: mã hàng không có trong danh mục')
  expect(message.closest('tr')).toHaveTextContent('HH-E')
})

it('người lập chỉ thuộc một công ty thì chọn sẵn, không đòi chọn nữa', async () => {
  vi.spyOn(productionRequestApi, 'options').mockImplementation((kind) =>
    Promise.resolve(kind === 'own_company' ? [{ id: 2, name: 'Công ty B' }] : []),
  )
  const user = openPage(routes.requestNew)
  await waitFor(() => expect(screen.getByLabelText('Công ty')).toHaveTextContent('Công ty B'))
  await user.click(screen.getByRole('button', { name: 'Lưu' }))
  //  Dòng hàng còn trống nên vẫn có lỗi, nhưng không phải ở ô Công ty.
  expect(toast.error).toHaveBeenCalled()
  expect(screen.queryByText('Chọn công ty', { selector: 'p' })).not.toBeInTheDocument()
})

it('công ty ngoài phạm vi: báo ngay dưới ô Công ty, chữ đã gõ còn nguyên', async () => {
  const message = 'Công ty nằm ngoài phạm vi của bạn'
  vi.spyOn(productionRequestApi, 'save').mockRejectedValue({
    response: { status: 400, data: { error: { code: 'validation_error', message, details: { errors: [{ field: 'company_id', message }] } } } },
  })
  const user = openPage(routes.requestEdit(24))
  await user.type(await screen.findByLabelText('Ghi chú'), 'giữ chữ này')
  await user.click(screen.getByRole('button', { name: 'Lưu' }))
  expect(await screen.findByText(message)).toBeInTheDocument()
  expect(screen.getByLabelText('Ghi chú')).toHaveDisplayValue(/giữ chữ này/)
})

it('chưa khai luồng duyệt: báo cảnh báo, không báo đã gửi duyệt', async () => {
  const request = await productionRequestApi.detail(24)
  vi.spyOn(productionRequestApi, 'submit').mockResolvedValue({ ...request, warnings: [NO_FLOW] })
  const user = openPage(routes.requestDetail(24))
  await user.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
  await waitFor(() => expect(toast.warning).toHaveBeenCalledWith(NO_FLOW.message))
  expect(toast.success).not.toHaveBeenCalled()
})

it('máy chủ lỗi: báo không tải được, bấm Thử lại thì mở ra, không nói đã bị xóa', async () => {
  const request = await productionRequestApi.detail(23)
  const detail = vi.spyOn(productionRequestApi, 'detail').mockRejectedValue({ response: { status: 502 } })
  const user = openPage(routes.requestDetail(23))
  expect(await screen.findByText('Không tải được yêu cầu sản xuất')).toBeInTheDocument()
  expect(screen.queryByText(/bị xóa/)).not.toBeInTheDocument()
  detail.mockResolvedValue(request)
  await user.click(screen.getByRole('button', { name: 'Thử lại' }))
  expect(await screen.findByText('Sản phẩm yêu cầu và tiến độ')).toBeInTheDocument()
})

it('duyệt xong mà yêu cầu ra ngoài phạm vi xem: báo không tìm thấy, không giữ trang cũ', async () => {
  const request = await productionRequestApi.detail(23)
  const detail = vi.spyOn(productionRequestApi, 'detail').mockResolvedValue(request)
  vi.spyOn(productionRequestApi, 'decide').mockImplementation(() => {
    detail.mockRejectedValue({ response: { status: 404 } })
    return Promise.resolve({})
  })
  const user = openPage(routes.requestDetail(23))
  await user.click(await screen.findByRole('button', { name: 'Duyệt' }))
  expect(await screen.findByText('Không tìm thấy yêu cầu sản xuất')).toBeInTheDocument()
})

it('lưu và gửi mà chưa khai luồng: chỉ báo đã lưu', async () => {
  const request = await productionRequestApi.detail(24)
  vi.spyOn(productionRequestApi, 'save').mockResolvedValue({ ...request, warnings: [NO_FLOW] })
  const user = openPage(routes.requestEdit(24))
  await user.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
  await waitFor(() => expect(toast.success).toHaveBeenCalledWith('Đã lưu YCSX00024'))
  expect(toast.warning).toHaveBeenCalledWith(NO_FLOW.message)
})

it('sửa rồi gửi duyệt: phiếu hết sửa được ngay khi tải lại, vẫn phải về trang chi tiết', async () => {
  const request = await productionRequestApi.detail(24)
  const sent = { ...request, status: 20 as const, actions: { ...request.actions, can_edit: false, can_submit: false } }
  const detail = vi.spyOn(productionRequestApi, 'detail').mockResolvedValue(request)
  vi.spyOn(productionRequestApi, 'save').mockImplementation(() => {
    detail.mockResolvedValue(sent)
    return Promise.resolve(sent)
  })
  //  Danh mục về chậm hơn phiếu, như máy chủ thật: phiếu mới đã có trong khi lệnh lưu còn chờ làm mới xong.
  vi.spyOn(productionRequestApi, 'options').mockImplementation(
    () => new Promise((resolve) => setTimeout(() => resolve([]), 50)),
  )
  const user = openPage(routes.requestEdit(24))
  await user.click(await screen.findByRole('button', { name: 'Gửi duyệt' }))
  expect(await screen.findByText('Lịch sử phê duyệt', {}, { timeout: 4000 })).toBeInTheDocument()
  expect(screen.queryByText(`Không sửa được ${request.code}`)).not.toBeInTheDocument()
})
