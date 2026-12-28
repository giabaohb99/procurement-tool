import { create } from 'zustand'

import { queryClient, tokenStorage } from '@/core/api'
import { appConfig } from '@/core/config/app-config'
import { logger } from '@/core/telemetry/logger'
import { authService } from './auth-service'
import type { AuthUser, LoginCredentials, LoginResponse } from './auth-types'

interface AuthState {
  user: AuthUser | null
  /** Đang xử lý login — dùng để khóa nút submit. */
  isLoggingIn: boolean
  login: (credentials: LoginCredentials) => Promise<void>
  /** Đăng nhập bằng JWT của Google Identity Services (bao-CR-406). */
  loginGoogle: (credential: string) => Promise<void>
  logout: () => void
  /**
   * Đổi sang tài khoản khác mà KHÔNG đăng xuất trước (menu Đổi tài khoản nhanh của bản DEV): đăng nhập tài khoản mới trước,
   * hỏng thì ném lỗi và mọi thứ giữ nguyên (người đang dùng, trang đang mở); được thì bỏ phiên cũ, xóa bộ nhớ đệm truy vấn
   * rồi mới đổi người.
   */
  switchAccount: (credentials: LoginCredentials) => Promise<void>
  /** Ghi đè hồ sơ (dùng khi refresh token trả về profile mới, hoặc user tự sửa). */
  setUser: (user: AuthUser | null) => void
}

/** Đọc hồ sơ đã lưu để khỏi nháy màn hình login khi F5. */
function readStoredUser(): AuthUser | null {
  try {
    const raw = localStorage.getItem(appConfig.storageKeys.user)
    return raw ? (JSON.parse(raw) as AuthUser) : null
  } catch (error) {
    logger.warn('Hồ sơ trong localStorage hỏng, bỏ qua', error)
    return null
  }
}

/**
 * Ghi phiên xuống máy. Tách ra vì hai cửa đăng nhập (mật khẩu và Google) phải mở
 * phiên y hệt nhau — chép hai bản thì sau này thêm một bước là quên mất một cửa.
 */
function persistSession({ access_token, refresh_token, user }: LoginResponse) {
  tokenStorage.setTokens(access_token, refresh_token)
  localStorage.setItem(appConfig.storageKeys.user, JSON.stringify(user))
}

/** Dọn dữ liệu của người vừa rời phiên: bộ nhớ đệm truy vấn và bộ lọc nhớ theo tab. Dùng chung cho đăng xuất và đổi tài khoản. */
function clearUserData() {
  // Xóa cache React Query: tránh người kế tiếp đăng nhập trên cùng máy
  // nhìn thấy dữ liệu của tài khoản trước trong khoảnh khắc đầu.
  queryClient.clear()
  //  Bộ lọc nhớ theo tab của các màn danh sách (`useRememberedListSearch`, kh-NT2-2).
  //  Khóa đã có mã tài khoản nên người sau không đọc được; dọn luôn cho sạch.
  try {
    for (const key of Object.keys(sessionStorage)) {
      if (key.startsWith('list-search:')) sessionStorage.removeItem(key)
    }
  } catch {
    //  Trình duyệt chặn bộ nhớ: không có gì để dọn.
  }
}

/**
 * Không dùng middleware `persist`: token phải ghi trước cả khi store khởi tạo
 * (http-client đọc token ở interceptor), nên ghi tay qua `tokenStorage` cho rõ thứ tự.
 */
export const useAuthStore = create<AuthState>((set) => ({
  user: readStoredUser(),
  isLoggingIn: false,

  login: async (credentials) => {
    set({ isLoggingIn: true })
    try {
      const session = await authService.login(credentials)
      persistSession(session)
      set({ user: session.user })
    } finally {
      set({ isLoggingIn: false })
    }
  },

  loginGoogle: async (credential) => {
    set({ isLoggingIn: true })
    try {
      const session = await authService.loginGoogle(credential)
      persistSession(session)
      set({ user: session.user })
    } finally {
      set({ isLoggingIn: false })
    }
  },

  logout: () => {
    void authService.logout().catch(() => {}) // best-effort, không chặn việc thoát
    tokenStorage.clear()
    clearUserData()
    set({ user: null })
  },

  switchAccount: async (credentials) => {
    set({ isLoggingIn: true })
    try {
      //  Đăng nhập TRƯỚC: sai mật khẩu thì ném lỗi ở đây, token và người đang dùng còn nguyên, không văng ra trang đăng nhập.
      const session = await authService.login(credentials)
      //  Bỏ phiên cũ khi token cũ còn trong máy (best-effort), rồi mới ghi phiên mới.
      await authService.logout().catch(() => {})
      //  Chặn các truy vấn đang bay bằng token cũ ghi đè dữ liệu người trước vào bộ nhớ đệm sau khi xóa.
      await queryClient.cancelQueries()
      persistSession(session)
      clearUserData()
      //  Người dùng không lúc nào rỗng nên `ProtectedRoute` không chuyển trang: đứng nguyên trang đang mở; tài khoản mới không
      //  có quyền xem trang đó thì cổng quyền của route đưa về trang chủ.
      set({ user: session.user })
    } finally {
      set({ isLoggingIn: false })
    }
  },

  setUser: (user) => {
    if (user) localStorage.setItem(appConfig.storageKeys.user, JSON.stringify(user))
    else localStorage.removeItem(appConfig.storageKeys.user)
    set({ user })
  },
}))
