import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import type * as OrderApi from '../api/production-order-api'

const getOrder = vi.hoisted(() => vi.fn())
vi.mock('../api/production-order-api', async (importOriginal) => ({
  ...(await importOriginal<typeof OrderApi>()),
  getProductionOrder: getOrder,
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
}))

import { appRoutes } from '@/shared/constants/app-routes'
import { isNotFound } from '../utils/api-error'
import { ProductionOrderDetailPage } from './production-order-detail-page'

function openPage() {
  const router = createMemoryRouter([{ path: `${appRoutes.production.orders}/:id`, element: <ProductionOrderDetailPage /> }], {
    initialEntries: [appRoutes.production.orderDetail(31)],
  })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
}

describe('chi tiết đơn khi máy chủ lỗi', () => {
  it('502 thì báo không tải được và có Thử lại, không báo đơn đã bị xóa', async () => {
    getOrder.mockRejectedValueOnce({ response: { status: 502 } })
    getOrder.mockRejectedValueOnce({ response: { status: 404 } })
    openPage()
    expect(await screen.findByText('Không tải được đơn hàng sản xuất')).toBeInTheDocument()
    expect(screen.queryByText('Không tìm thấy đơn hàng sản xuất')).toBeNull()
    fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }))
    expect(await screen.findByText('Không tìm thấy đơn hàng sản xuất')).toBeInTheDocument()
  })

  it('isNotFound: 404, 403 là không tìm thấy; 502 và lỗi mạng thì không', () => {
    expect(isNotFound({ response: { status: 404 } })).toBe(true)
    expect(isNotFound({ response: { status: 403 } })).toBe(true)
    expect(isNotFound({ response: { status: 502 } })).toBe(false)
    expect(isNotFound(new Error('Network Error'))).toBe(false)
  })
})
