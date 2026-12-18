import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { expect, it, vi } from 'vitest'

import { apiPost } from '@/core/api'
import { resolveFormFields } from '@/shared/crud'
import { SUPPLIER_CRUD_CONFIG } from '../config/supplier-crud'
import { productionModule } from '../routes'

vi.mock('@/core/api', () => ({ apiPost: vi.fn(), apiGet: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))

it('mở trang thêm nhà cung cấp và chuyển sang chi tiết sau khi tạo', async () => {
  const user = userEvent.setup()
  const path = SUPPLIER_CRUD_CONFIG.createRoute ?? ''
  expect(path).toBe('/production/suppliers/new')
  const router = createMemoryRouter(
    [
      ...productionModule.routes.filter((route) => route.path === path),
      { path: '/production/suppliers/:id', element: <div>Chi tiết nhà cung cấp</div> },
    ],
    { initialEntries: [path] },
  )
  await router.navigate(path, { replace: true })
  render(
    <QueryClientProvider client={new QueryClient()}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  await screen.findByRole('heading', { name: 'Thêm nhà cung cấp' })
  expect(
    screen.getAllByRole('heading', { level: 3 }).map((heading) => heading.textContent),
  ).toEqual([
    'Thông tin pháp lý',
    'Liên hệ',
    'Thanh toán và hóa đơn',
    'Tài khoản ngân hàng',
    'Kiểm tra và đổi trả',
    'Thiết lập giao dịch',
  ])
  expect(screen.getAllByRole('textbox')[0]).toBe(screen.getByLabelText(/Tên pháp lý/))
  for (const input of screen.getAllByRole('spinbutton')) {
    expect(input).not.toHaveClass('max-w-[220px]')
  }
  for (const input of screen.getAllByRole('textbox')) {
    expect(input.closest('.col-span-full')).toBeNull()
  }
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(screen.getByRole('link', { name: /Danh sách/ })).toHaveAttribute(
    'href',
    '/production/suppliers',
  )
  vi.mocked(apiPost).mockResolvedValue({ id: 42 })
  await user.type(screen.getByLabelText(/Tên viết tắt/), 'ABC')
  await user.type(screen.getByLabelText(/Tên pháp lý/), 'Công ty ABC')
  await user.click(screen.getByRole('button', { name: 'Tạo nhà cung cấp' }))
  await screen.findByText('Chi tiết nhà cung cấp')
  expect(router.state.location.pathname).toBe('/production/suppliers/42')
})

it('giữ các ô số rộng hết cột cả khi sửa nhà cung cấp', () => {
  const fields = resolveFormFields(SUPPLIER_CRUD_CONFIG.formFields, {})
  for (const name of ['vat', 'inspection_days', 'return_days']) {
    expect(fields.find((field) => field.name === name)?.fitColumn).toBe(true)
  }
})
