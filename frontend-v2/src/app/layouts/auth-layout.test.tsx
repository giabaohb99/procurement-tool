import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const auth = vi.hoisted(() => ({ isAuthenticated: true }))
vi.mock('@/core/auth/use-auth', () => ({ useAuth: () => auth }))

import { appRoutes } from '@/shared/constants/app-routes'
import { AuthLayout } from './auth-layout'

function renderAt(state: unknown) {
  render(
    <MemoryRouter initialEntries={[{ pathname: appRoutes.login, state }]}>
      <Routes>
        <Route element={<AuthLayout />}>
          <Route path={appRoutes.login} element={<p>trang đăng nhập</p>} />
        </Route>
        <Route path={appRoutes.launcher} element={<p>trang chủ</p>} />
        <Route path="/production/orders/:id" element={<p>chi tiết đơn</p>} />
      </Routes>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  auth.isAuthenticated = true
})

describe('AuthLayout: đăng nhập xong quay lại trang cũ (menu Đổi tài khoản nhanh "Đứng nguyên trang")', () => {
  it('có trang cũ do ProtectedRoute nhớ thì quay lại đúng trang đó, giữ cả tham số', () => {
    renderAt({ from: { pathname: '/production/orders/15', search: '?tab=1', hash: '' } })
    expect(screen.getByText('chi tiết đơn')).toBeInTheDocument()
  })

  it('không có trang cũ (tự mở /login khi đã đăng nhập) thì về trang chủ như trước', () => {
    renderAt(null)
    expect(screen.getByText('trang chủ')).toBeInTheDocument()
  })

  it('trang cũ là chính /login thì không quay vòng, về trang chủ', () => {
    renderAt({ from: { pathname: appRoutes.login } })
    expect(screen.getByText('trang chủ')).toBeInTheDocument()
  })

  it('chưa đăng nhập thì vẫn hiện màn đăng nhập', () => {
    auth.isAuthenticated = false
    renderAt({ from: { pathname: '/production/orders/15' } })
    expect(screen.getByText('trang đăng nhập')).toBeInTheDocument()
  })
})
