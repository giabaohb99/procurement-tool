import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { act, render, screen } from '@testing-library/react'
import { useState } from 'react'
import { createMemoryRouter, RouterProvider } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('@/core/auth/use-auth-sync', () => ({ useAuthSync: () => undefined }))
vi.mock('@/core/telemetry/route-telemetry', () => ({ RouteTelemetry: () => null }))

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import { appRoutes } from '@/shared/constants/app-routes'
import { ProtectedRoute } from './protected-route'

const person = (id: number): AuthUser => ({ id, email: `u${id}@vd.local`, full_name: `Người ${id}` }) as AuthUser

/** Máy chủ giả: người 1 xem được đơn 15, người khác bị 404. */
const server = vi.hoisted(() => ({ calls: 0 }))
async function readOrder(): Promise<string> {
  server.calls += 1
  if (useAuthStore.getState().user?.id !== 1) throw Object.assign(new Error('404'), { response: { status: 404 } })
  return 'Đơn DHSX00015 của người 1'
}

function OrderPage() {
  //  Trạng thái cục bộ: phải về mặc định khi đổi người.
  const [opened, setOpened] = useState(false)
  const { data, isError } = useQuery({ queryKey: ['order', 15], queryFn: readOrder, retry: false })
  return (
    <div>
      {isError ? <p>Không tìm thấy</p> : <p>{data ?? 'đang tải'}</p>}
      <button type="button" onClick={() => setOpened(true)}>
        {opened ? 'hộp đang mở' : 'mở hộp'}
      </button>
    </div>
  )
}

function openPage() {
  const router = createMemoryRouter(
    [
      {
        element: <ProtectedRoute />,
        children: [{ path: '/production/orders/:id', element: <OrderPage /> }],
      },
      { path: appRoutes.login, element: <p>trang đăng nhập</p> },
    ],
    { initialEntries: ['/production/orders/15'] },
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, client }
}

beforeEach(() => {
  server.calls = 0
  useAuthStore.setState({ user: person(1) })
})

describe('ProtectedRoute: đổi người dùng thì dựng lại cây màn hình', () => {
  it('đổi sang người không được xem: không còn dữ liệu, nút, trạng thái của người cũ; hiện Không tìm thấy, đứng nguyên trang', async () => {
    const { router, client } = openPage()
    expect(await screen.findByText('Đơn DHSX00015 của người 1')).toBeInTheDocument()
    act(() => screen.getByRole('button', { name: 'mở hộp' }).click())
    expect(screen.getByRole('button', { name: 'hộp đang mở' })).toBeInTheDocument()

    //  Như `switchAccount`: xóa bộ nhớ đệm rồi đổi người; người dùng không lúc nào rỗng.
    act(() => {
      client.clear()
      useAuthStore.setState({ user: person(2) })
    })

    expect(await screen.findByText('Không tìm thấy')).toBeInTheDocument()
    expect(screen.queryByText('Đơn DHSX00015 của người 1')).toBeNull()
    expect(screen.getByRole('button', { name: 'mở hộp' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/production/orders/15')
    expect(server.calls).toBe(2)
  })

  it('cùng người (làm mới hồ sơ) thì không dựng lại, không đọc lại', async () => {
    openPage()
    await screen.findByText('Đơn DHSX00015 của người 1')
    act(() => screen.getByRole('button', { name: 'mở hộp' }).click())
    act(() => useAuthStore.setState({ user: { ...person(1), full_name: 'Tên mới' } }))
    expect(screen.getByRole('button', { name: 'hộp đang mở' })).toBeInTheDocument()
    expect(server.calls).toBe(1)
  })

  it('đường thường: đăng xuất về trang đăng nhập, người khác đăng nhập lại thì trang dựng từ đầu theo người mới', async () => {
    const { router, client } = openPage()
    await screen.findByText('Đơn DHSX00015 của người 1')
    act(() => useAuthStore.setState({ user: null }))
    expect(await screen.findByText('trang đăng nhập')).toBeInTheDocument()
    client.clear()

    act(() => useAuthStore.setState({ user: person(3) }))
    await act(() => router.navigate('/production/orders/15'))
    expect(await screen.findByText('Không tìm thấy')).toBeInTheDocument()
    expect(screen.queryByText('Đơn DHSX00015 của người 1')).toBeNull()
  })
})
