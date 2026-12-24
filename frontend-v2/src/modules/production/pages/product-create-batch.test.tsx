import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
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
type Row = { code: string }

beforeAll(async () => {
  await import('./product-create-page')
}, 60_000)

beforeEach(() => {
  vi.mocked(apiPost).mockReset()
  vi.mocked(apiGet).mockImplementation(async (url: string, config?: unknown) => {
    const params = (config as { params?: Record<string, unknown> } | undefined)?.params ?? {}
    if (url === '/api/item-groups') return { items: [{ id: 5, name: 'Nắp Hdpe' }] }
    if (url === '/api/attributes') return { items: params.item_group_id ? [{ ...MATERIAL, is_required: true }, COLOR] : [MATERIAL, COLOR] }
    if (url === '/api/products/code-suggestion') return { code: 'NAP1', codes: ['NAP1', 'NAP2', 'NAP3'], prefix: 'NAP', basis: 'item_group' }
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

//  Anh Được bảo gỡ khung này khỏi trang Thêm ngày 24/12/2026 (duoc-CR-894); mã nguồn còn giữ, gắn lại thì bật bài kiểm.
it.skip('turns one form into several codes and sends exactly the table on screen', async () => {
  const user = userEvent.setup()
  vi.mocked(apiPost).mockImplementation(async (url: string, body?: unknown) =>
    url === '/api/products/batch-check' ? (body as { rows: Row[] }).rows.map(() => ({ taken: null, similar: [] })) : [])
  const router = await openWithGroup(user)
  await user.click(screen.getByRole('button', { name: 'Trắng' }))
  await user.click(screen.getByRole('button', { name: /Tạo nhiều mã một lượt/ }))
  expect(screen.queryByLabelText(/^Mã hàng/)).toBeNull()
  await user.click(await screen.findByRole('button', { name: 'Chất liệu' }))
  await user.click(screen.getByRole('button', { name: /Chọn các giá trị của Chất liệu/ }))
  await user.click(await screen.findByText('Nắp HDPE'))
  await user.click(screen.getByText('PET'))
  await user.keyboard('{Escape}')
  expect(await screen.findByText('2 mã sẽ tạo')).toBeInTheDocument()
  expect(screen.getByText('Đã điền 2/2 ô')).toBeInTheDocument()
  const second = screen.getByLabelText('Mã hàng của PET')
  await user.clear(second)
  await user.type(second, 'nap 77')
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  await user.click(await screen.findByRole('button', { name: 'Tạo 2 mã' }))
  await waitFor(() => expect(router.state.location.pathname).toBe('/production/products'))
  const sent = vi.mocked(apiPost).mock.calls.filter(([url]) => url === '/api/products/batch')
  expect(sent).toHaveLength(1)
  const body = sent[0]?.[1] as { base: Record<string, unknown>; rows: unknown[] }
  expect(body.base).toMatchObject({ item_role: 1, item_group: 'Nắp Hdpe' })
  expect(body.base).not.toHaveProperty('variants')
  expect(body.rows).toEqual([
    { code: 'NAP1', name: 'Nắp HDPE trắng', items: [{ attribute_id: 1, option_id: 11 }, { attribute_id: 2, option_id: 21 }] },
    { code: 'NAP77', name: 'Nắp PET trắng', items: [{ attribute_id: 1, option_id: 12 }, { attribute_id: 2, option_id: 21 }] },
  ])
  expect(vi.mocked(apiPost).mock.calls.some(([url]) => url === '/api/products')).toBe(false)
}, 20_000)

//  Anh Được bảo gỡ khung này khỏi trang Thêm ngày 24/12/2026 (duoc-CR-894); mã nguồn còn giữ, gắn lại thì bật bài kiểm.
it.skip('shows a clash under its own row and keeps the form when the server refuses the batch', async () => {
  const user = userEvent.setup()
  vi.mocked(apiPost).mockImplementation(async (url: string, body?: unknown) => {
    if (url === '/api/products/batch') throw new Error('400')
    if (url !== '/api/products/batch-check') return []
    return (body as { rows: Row[] }).rows.map((row) => ({ taken: row.code === 'NAP1' ? { id: 7, code: 'NAP1', name: 'Nắp cũ' } : null, similar: [] }))
  })
  const router = await openWithGroup(user)
  await user.click(screen.getByRole('button', { name: 'PET' }))
  await user.click(screen.getByRole('button', { name: /Tạo nhiều mã một lượt/ }))
  //  Giá trị đang có ở ô chung được đem xuống, nên bấm thẻ là có ngay một dòng.
  await user.click(await screen.findByRole('button', { name: 'Chất liệu' }))
  expect(await screen.findByRole('link', { name: 'NAP1' })).toHaveAttribute('href', '/production/products/7')
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  expect(await screen.findByText('Còn dòng chưa có tên hàng.')).toBeInTheDocument()
  await user.type(screen.getByLabelText('Tên chung'), 'Nắp')
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  await user.click(await screen.findByRole('button', { name: 'Tạo 1 mã' }))
  await waitFor(() => expect(vi.mocked(apiPost).mock.calls.some(([url]) => url === '/api/products/batch')).toBe(true))
  expect(router.state.location.pathname).toBe(PATH)
  expect(screen.getByText('1 mã sẽ tạo')).toBeInTheDocument()
}, 20_000)
