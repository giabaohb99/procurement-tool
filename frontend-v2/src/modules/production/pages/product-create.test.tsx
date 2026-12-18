import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { expect, it, vi } from 'vitest'

import { apiPatch, apiPost } from '@/core/api'
import { PRODUCT_CRUD_CONFIG } from '../config/product-crud'
import { productionModule } from '../routes'

vi.mock('@/core/api', () => ({
  apiPatch: vi.fn(),
  apiPost: vi.fn(),
  apiGet: vi.fn().mockResolvedValue([]),
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))

it('mở trang thêm sản phẩm và chuyển sang chi tiết sau khi tạo', async () => {
  const user = userEvent.setup()
  const path = PRODUCT_CRUD_CONFIG.createRoute ?? ''
  expect(path).toBe('/production/products/new')
  const router = createMemoryRouter(
    [
      ...productionModule.routes.filter((route) => route.path === path),
      { path: '/production/products/:id', element: <div>Chi tiết sản phẩm</div> },
    ],
    { initialEntries: [path] },
  )
  await router.navigate(path, { replace: true })
  render(
    <QueryClientProvider client={new QueryClient()}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  await screen.findByRole('heading', { name: 'Thêm sản phẩm' })
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(screen.getByText('Tải ảnh lên')).toBeInTheDocument()
  expect(screen.getByRole('link', { name: /Danh sách/ })).toHaveAttribute(
    'href',
    '/production/products',
  )
  vi.mocked(apiPost)
    .mockResolvedValueOnce({ id: 42 })
    .mockResolvedValueOnce([{ id: 71 }, { id: 72 }])
  vi.spyOn(URL, 'createObjectURL').mockReturnValueOnce('blob:a').mockReturnValueOnce('blob:b')
  await user.type(screen.getByLabelText(/Mã hàng/), 'SP001')
  await user.type(screen.getByLabelText(/Tên hàng/), 'Chai 500 ml')
  const a = new File(['a'], 'a.jpg', { type: 'image/jpeg' })
  const b = new File(['b'], 'b.jpg', { type: 'image/jpeg' })
  await user.upload(screen.getByLabelText('Chọn ảnh sản phẩm'), [a, b])
  await user.click(screen.getByText('Đặt làm đại diện'))
  expect(screen.getAllByRole('img')[0]).toHaveAttribute('alt', 'b.jpg')
  expect(apiPost).not.toHaveBeenCalled()
  await user.click(screen.getByRole('button', { name: 'Tạo sản phẩm' }))
  await screen.findByText('Chi tiết sản phẩm')
  const body = vi.mocked(apiPost).mock.calls[1][1] as FormData
  expect(body.get('entity_id')).toBe('42')
  expect(body.getAll('files')).toEqual([b, a])
  expect(apiPatch).toHaveBeenCalledWith('/api/attachments/reorder', {
    entity: 'product',
    entity_id: 42,
    ordered_link_ids: [71, 72],
  })
  expect(router.state.location.pathname).toBe('/production/products/42')
  expect(vi.mocked(apiPost).mock.calls[0]?.[1]).toMatchObject({
    code: 'SP001',
    name: 'Chai 500 ml',
  })
})
