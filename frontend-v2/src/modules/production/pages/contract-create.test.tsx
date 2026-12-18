import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { expect, it, vi } from 'vitest'

import { apiPost } from '@/core/api'
import { CONTRACT_CRUD_CONFIG } from '../config/contract-crud'
import { productionModule } from '../routes'

vi.mock('@/core/api', () => ({ apiPost: vi.fn(), apiGet: vi.fn().mockResolvedValue([]) }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAny: () => true }),
}))

it('mở trang thêm hợp đồng và chuyển sang chi tiết sau khi tạo', async () => {
  const user = userEvent.setup()
  const path = CONTRACT_CRUD_CONFIG.createRoute ?? ''
  expect(path).toBe('/production/contracts/new')
  const router = createMemoryRouter(
    [
      ...productionModule.routes.filter((route) => route.path === path),
      { path: '/production/contracts/:id', element: <div>Chi tiết hợp đồng</div> },
    ],
    { initialEntries: [path] },
  )
  await router.navigate(path, { replace: true })
  render(
    <QueryClientProvider client={new QueryClient()}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  await screen.findByRole('heading', { name: 'Thêm hợp đồng' })
  expect(
    screen.getAllByRole('heading', { level: 3 }).map((heading) => heading.textContent),
  ).toEqual(['Thông tin hợp đồng', 'Các bên ký kết', 'Thời hạn và ký kết'])
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(screen.getByRole('link', { name: /Danh sách/ })).toHaveAttribute(
    'href',
    '/production/contracts',
  )
  expect(screen.queryByText('Đang gia hạn')).toBeNull()
  vi.mocked(apiPost).mockResolvedValue({ id: 42 })
  await user.type(screen.getByLabelText(/Tên hợp đồng/), 'Cung ứng bao bì')
  await user.click(screen.getByRole('button', { name: 'Tạo hợp đồng' }))
  await screen.findByText('Chi tiết hợp đồng')
  expect(router.state.location.pathname).toBe('/production/contracts/42')
  expect(vi.mocked(apiPost).mock.calls[0]?.[1]).toMatchObject({
    title: 'Cung ứng bao bì',
    party_type: 'supplier',
    contract_type: 'purchase',
    signed: true,
    status: 'active',
  })
})
