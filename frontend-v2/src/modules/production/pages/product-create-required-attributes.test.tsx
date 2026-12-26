import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeAll, beforeEach, expect, it, vi } from 'vitest'

import { apiGet, apiPost } from '@/core/api'
import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'
import { productionModule } from '../routes'

vi.mock('@/core/api', () => ({ apiPatch: vi.fn(), apiPost: vi.fn(), apiGet: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => true, canAny: () => true }) }))

const PATH = '/production/products/new'
const option = (id: number, label: string) => ({ id, attribute_id: 1, code: label, label, sort_order: id, is_active: true })
const MATERIAL = {
  id: 1, code: 'chat_lieu', name: 'Chất liệu', data_type: 4, unit_id: null, unit_name: '', is_active: true, sort_order: 1, options: [option(11, 'Nắp HDPE'), option(12, 'PET')],
}
const COLOR = { ...MATERIAL, id: 2, code: 'mau_sac', name: 'Màu sắc', options: [option(21, 'Trắng')] }

beforeAll(async () => {
  await import('./product-create-page')
}, 60_000)

beforeEach(() => {
  vi.mocked(apiPost).mockReset()
  vi.mocked(apiGet).mockImplementation(async (url: string, config?: unknown) => {
    const params = (config as { params?: Record<string, unknown> } | undefined)?.params ?? {}
    if (url === '/api/item-groups') return { items: [{ id: 5, name: 'Nắp Hdpe' }] }
    if (url === '/api/units') return { items: [{ name: 'Cái' }] }
    if (url === '/api/attributes') return { items: params.item_group_id ? [{ ...MATERIAL, is_required: true }, COLOR] : [MATERIAL, COLOR] }
    if (url === '/api/products/code-suggestion') return { code: 'NAP1', prefix: 'NAP', basis: 'item_group' }
    if (url === '/api/products/code-check') return { code: params.code, exists: false, product_id: null, product_code: '', product_name: '' }
    return []
  })
})

async function openWithGroup(user: ReturnType<typeof userEvent.setup>) {
  const router = createMemoryRouter(
    [...productionModule.routes.filter((route) => route.path === PATH), { path: '/production/products', element: <div>Danh sách sản phẩm</div> }],
    { initialEntries: [PATH] },
  )
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
      <ConfirmDialogHost />
    </QueryClientProvider>,
  )
  await user.click(await screen.findByRole('combobox', { name: /Loại mã/ }))
  await user.click(await screen.findByRole('option', { name: 'Vật tư bao bì' }))
  await user.click(screen.getByText('Chọn phân loại hàng'))
  await user.click(await screen.findByText('Nắp Hdpe'))
  await screen.findByText('Đã điền 0/2 ô')
  return router
}

it('blocks create while a required attribute is empty and counts the filled boxes', async () => {
  const user = userEvent.setup()
  await openWithGroup(user)
  await user.type(screen.getByLabelText(/Mã hàng/), 'NAP9')
  await user.type(screen.getByLabelText(/Tên hàng/), 'Nắp')
  await user.click(screen.getByText('Chọn ĐVT'))
  await user.click(await screen.findByText('Cái'))
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('Còn thiếu ô bắt buộc: Chất liệu')
  expect(screen.queryByRole('button', { name: 'Tạo mã' })).toBeNull()
  await user.click(screen.getByRole('button', { name: 'PET' }))
  expect(screen.getByText('Đã điền 1/2 ô')).toBeInTheDocument()
  expect(screen.queryByText(/Còn thiếu ô bắt buộc/)).toBeNull()
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  expect(await screen.findByRole('button', { name: 'Tạo mã' })).toBeInTheDocument()
  //  Đóng hộp hỏi lại, kẻo nó còn che trang của bài sau.
  await user.click(screen.getByRole('button', { name: 'Xem lại' }))
}, 15_000)
