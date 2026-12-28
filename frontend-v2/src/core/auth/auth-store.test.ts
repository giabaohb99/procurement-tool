import { beforeEach, describe, expect, it, vi } from 'vitest'

import { appConfig } from '@/core/config/app-config'
import type { AuthUser, LoginResponse } from './auth-types'

const setTokens = vi.fn()
const clear = vi.fn()

const queryClear = vi.fn()
const cancelQueries = vi.fn(async () => undefined)
const serviceLogout = vi.fn(() => Promise.resolve(null))

vi.mock('@/core/api', () => ({
  queryClient: { clear: () => queryClear(), cancelQueries: () => cancelQueries() },
  tokenStorage: {
    setTokens: (...args: unknown[]) => setTokens(...args),
    clear: () => clear(),
  },
}))

const login = vi.fn()
const loginGoogle = vi.fn()

vi.mock('./auth-service', () => ({
  authService: {
    login: (...args: unknown[]) => login(...args),
    loginGoogle: (...args: unknown[]) => loginGoogle(...args),
    logout: () => serviceLogout(),
  },
}))

const { useAuthStore } = await import('./auth-store')

/** Hồ sơ tối thiểu — store chỉ cất nguyên khối chứ không đọc vào trong. */
const user = { id: 7, username: 'NV007' } as unknown as AuthUser

function session(overrides: Partial<LoginResponse> = {}): LoginResponse {
  return {
    access_token: 'access-1',
    refresh_token: 'refresh-1',
    user,
    ...overrides,
  } as LoginResponse
}

beforeEach(() => {
  vi.clearAllMocks()
  localStorage.clear()
  useAuthStore.setState({ user: null, isLoggingIn: false })
})

describe('auth store — two login doors (bao-CR-406)', () => {
  it('opens the exact same session for Google as for password', async () => {
    // Bẫy đã lường: chép tay nhánh Google rồi quên một bước (hay gặp nhất là
    // refresh_token) — phiên Google sống tới lúc access token hết hạn rồi đá
    // người dùng ra, mà không chỗ nào đỏ lên.
    login.mockResolvedValue(session())
    await useAuthStore.getState().login({ username: 'NV007', password: 'x' })
    const afterPassword = {
      tokens: setTokens.mock.calls,
      stored: localStorage.getItem(appConfig.storageKeys.user),
      user: useAuthStore.getState().user,
    }

    vi.clearAllMocks()
    localStorage.clear()
    useAuthStore.setState({ user: null })

    loginGoogle.mockResolvedValue(session())
    await useAuthStore.getState().loginGoogle('jwt-cua-google')

    expect(setTokens.mock.calls).toEqual(afterPassword.tokens)
    expect(localStorage.getItem(appConfig.storageKeys.user)).toBe(afterPassword.stored)
    expect(useAuthStore.getState().user).toEqual(afterPassword.user)
  })

  it('passes the Google credential through untouched', async () => {
    // JWT của Google có dấu chấm và ký tự base64url; cắt gọt hay encode thêm là
    // backend xác thực chữ ký hỏng.
    const credential = 'eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiIxMjMifQ.aGVsbG8td29ybGQ_-'
    loginGoogle.mockResolvedValue(session())
    await useAuthStore.getState().loginGoogle(credential)
    expect(loginGoogle).toHaveBeenCalledWith(credential)
  })

  it('unlocks the submit button when the Google door fails', async () => {
    // Google trả về JWT nhưng backend không tra ra hồ sơ nhân sự -> ném lỗi.
    // Thiếu `finally` thì nút Đăng nhập khóa vĩnh viễn, phải F5 mới nhập lại được.
    loginGoogle.mockRejectedValue(new Error('Email chua gan vao ho so nhan su'))
    await expect(useAuthStore.getState().loginGoogle('jwt')).rejects.toThrow()
    expect(useAuthStore.getState().isLoggingIn).toBe(false)
    expect(useAuthStore.getState().user).toBeNull()
    expect(setTokens).not.toHaveBeenCalled()
    expect(localStorage.getItem(appConfig.storageKeys.user)).toBeNull()
  })
})

describe('auth store — logout', () => {
  it('forgets the remembered list filters of this tab, and only those', () => {
    //  kh-NT2-2: bộ lọc nhớ theo tab (`list-search:<user>:<màn>`). Khóa có mã tài khoản
    //  nên người sau không đọc được, nhưng đăng xuất vẫn phải dọn — và chỉ dọn đúng chúng.
    sessionStorage.setItem('list-search:7:procurement.purchase-orders', '?status=approved')
    sessionStorage.setItem('list-search:7:procurement.surveys', '?pending=1')
    sessionStorage.setItem('other-feature', 'keep')

    useAuthStore.getState().logout()

    expect(sessionStorage.getItem('list-search:7:procurement.purchase-orders')).toBeNull()
    expect(sessionStorage.getItem('list-search:7:procurement.surveys')).toBeNull()
    expect(sessionStorage.getItem('other-feature')).toBe('keep')
  })
})

describe('auth store — switchAccount (menu Đổi tài khoản nhanh)', () => {
  const current = { id: 3, username: 'SX_QL' } as unknown as AuthUser

  it('sai mật khẩu: giữ nguyên người đang dùng, không xóa token, không xóa bộ nhớ đệm, không đăng xuất phiên cũ', async () => {
    useAuthStore.setState({ user: current })
    login.mockRejectedValueOnce(new Error('401'))
    await expect(useAuthStore.getState().switchAccount({ username: 'SX_CV', password: 'sai' })).rejects.toThrow('401')
    expect(useAuthStore.getState().user).toBe(current)
    expect(useAuthStore.getState().isLoggingIn).toBe(false)
    expect(clear).not.toHaveBeenCalled()
    expect(setTokens).not.toHaveBeenCalled()
    expect(queryClear).not.toHaveBeenCalled()
    expect(serviceLogout).not.toHaveBeenCalled()
  })

  it('đổi được: bỏ phiên cũ, ghi phiên mới, xóa bộ nhớ đệm, người dùng không lúc nào rỗng', async () => {
    useAuthStore.setState({ user: current })
    const seen: unknown[] = []
    const unsubscribe = useAuthStore.subscribe((state) => seen.push(state.user))
    login.mockResolvedValueOnce(session({ access_token: 'access-2', refresh_token: 'refresh-2' }))
    await useAuthStore.getState().switchAccount({ username: 'NV007', password: 'NV007' })
    unsubscribe()
    expect(serviceLogout).toHaveBeenCalledOnce()
    expect(cancelQueries).toHaveBeenCalledOnce()
    expect(setTokens).toHaveBeenCalledWith('access-2', 'refresh-2')
    expect(queryClear).toHaveBeenCalledOnce()
    expect(useAuthStore.getState().user).toBe(user)
    //  Không có lúc nào user = null, nên ProtectedRoute không chuyển sang trang đăng nhập.
    expect(seen).not.toContain(null)
  })
})
