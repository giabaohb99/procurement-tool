import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeAll, beforeEach, expect, it, vi } from 'vitest'

import { apiGet, apiPatch } from '@/core/api'
import { productionModule } from '../routes'

vi.mock('@/core/api', () => ({
  apiPatch: vi.fn(),
  apiPost: vi.fn(),
  apiDelete: vi.fn(),
  apiGet: vi.fn(),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))

//  Mã cũ nạp trước luật mới: Chưa phân loại, mã chữ thường có khoảng trắng (biên bản 21/12/2026, lượt thủ kho).
const OLD_PRODUCT = {
  id: 5, code: 'thu kho 01', name: 'Nhãn decal', is_active: true, item_role: 0, item_role_label: 'Chưa phân loại',
  item_group: 'Hàng sẵn kho ncc', unit: '', hh_code: 'TP01', hh_name: 'Chai 500', legal_name_id: null,
}

//  Nạp sẵn trang chi tiết (nhiều tab, mô-đun nặng) một lần; để bài đầu tự nạp thì vượt trần thời gian của từng bài.
beforeAll(async () => {
  await import('./product-detail-page')
}, 60_000)

beforeEach(() => {
  vi.mocked(apiPatch).mockReset()
  vi.mocked(apiGet).mockImplementation(async (url: string) => {
    if (url === '/api/products/5') return OLD_PRODUCT
    if (url === '/api/item-groups') return { items: [{ name: 'Nhãn Decal' }, { name: 'Hàng sẵn kho ncc' }] }
    return []
  })
})

//  Trang có thêm nút Lưu của khối khác (tính chất của mã); nút của biểu mẫu chính trỏ `form="crud-detail-form"`.
function clickMainSave(user: ReturnType<typeof userEvent.setup>) {
  const button = screen.getAllByRole('button', { name: 'Lưu' }).find((b) => b.getAttribute('form') === 'crud-detail-form')
  if (!button) throw new Error('Không thấy nút Lưu của biểu mẫu chính')
  return user.click(button)
}

async function renderDetail() {
  const route = productionModule.routes.find((r) => r.path === '/production/products/:id')
  const router = createMemoryRouter(route ? [route] : [], { initialEntries: ['/production/products/5'] })
  //  Tuyến nạp lười: đi tới trang một lần cho bộ định tuyến nạp xong mô-đun rồi mới vẽ.
  await router.navigate('/production/products/5', { replace: true })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
}

it('opens an old unclassified code, keeps its odd code and group, and saves without forcing a type', async () => {
  const user = userEvent.setup()
  await renderDetail()
  //  Trang nạp lười, lần đầu tải mô-đun chậm hơn trần một giây mặc định.
  const role = await screen.findByRole('combobox', { name: /Loại mã/ }, { timeout: 8000 })
  expect(role).toHaveTextContent('Chưa phân loại')
  //  Mã đã tạo: chỉ xem, không có ô nhập, không bị chuẩn hóa lùi.
  expect(screen.getAllByText('thu kho 01').length).toBeGreaterThan(0)
  expect(screen.queryByRole('textbox', { name: /Mã hàng/ })).toBeNull()
  //  Phân loại cũ nằm ngoài danh sách đã lọc vẫn hiện đúng.
  expect(screen.getAllByText('Hàng sẵn kho ncc').length).toBeGreaterThan(0)
  expect(screen.getByText('Dùng cho: TP01')).toBeInTheDocument()
  vi.mocked(apiPatch).mockResolvedValue(OLD_PRODUCT)
  await clickMainSave(user)
  await waitFor(() => expect(apiPatch).toHaveBeenCalled())
  expect(vi.mocked(apiPatch).mock.calls[0]?.[1]).toMatchObject({ item_role: 0, item_group: 'Hàng sẵn kho ncc' })
}, 20_000)

it('lets an editor change the code type on the detail page', async () => {
  const user = userEvent.setup()
  await renderDetail()
  await user.click(await screen.findByRole('combobox', { name: /Loại mã/ }, { timeout: 8000 }))
  await user.click(await screen.findByRole('option', { name: 'Vật tư bao bì' }))
  vi.mocked(apiPatch).mockResolvedValue({ ...OLD_PRODUCT, item_role: 1 })
  await clickMainSave(user)
  await waitFor(() => expect(apiPatch).toHaveBeenCalled())
  expect(vi.mocked(apiPatch).mock.calls[0]?.[1]).toMatchObject({ item_role: 1 })
}, 20_000)
