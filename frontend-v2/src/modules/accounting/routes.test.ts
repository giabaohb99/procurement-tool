import { describe, expect, it } from 'vitest'

import { ENTITIES } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'
import { VPN_NAV_GROUP } from './config/vpn-sections'
import { accountingModule } from './routes'

/**
 * Chốt phân quyền đường dẫn của phân hệ Kế toán (duoc-CR-805).
 *
 * Khung điều hướng MỞ mặc định: mục menu không khai khóa thì ai đăng nhập cũng
 * thấy, route không có mục menu gác thì ai cũng vào được. Nên mọi route ở đây
 * phải nằm sau một mục có khóa quyền CÓ THẬT ở backend.
 */
describe('phân hệ Kế toán — menu và phân quyền', () => {
  const entities: string[] = ENTITIES as unknown as string[]

  it('mọi mục menu đều khai khóa quyền có thật', () => {
    for (const item of accountingModule.nav) {
      const keys = [item.entity, ...(item.entities ?? [])].filter(Boolean)
      expect(keys.length, `mục "${item.label}" không có khóa quyền`).toBeGreaterThan(0)
      for (const key of keys) expect(entities, `mục "${item.label}" khai khóa lạ: ${key}`).toContain(key)
    }
  })

  it('cụm Phân quyền kết nối có đúng bốn mục, mỗi mục một khóa VPN riêng', () => {
    const group = accountingModule.nav.filter((item) => item.group === VPN_NAV_GROUP)
    expect(group.map((item) => item.entity)).toEqual(['vpn_access', 'vpn_server', 'vpn_device', 'vpn_session'])
  })

  it('Tổng quan hiện khi có quyền đọc BẤT KỲ khóa VPN nào', () => {
    const overview = accountingModule.nav.find((item) => item.path === appRoutes.accounting.root)
    expect(overview?.end).toBe(true)
    expect(overview?.entities).toEqual(['vpn_access', 'vpn_server', 'vpn_device', 'vpn_session'])
  })

  it('mọi route đều nằm dưới một mục menu có khóa quyền (route chi tiết đi theo tiền tố của danh sách)', () => {
    const navPaths = accountingModule.nav
      .filter((item) => item.path !== appRoutes.accounting.root)
      .map((item) => item.path)
    for (const route of accountingModule.routes) {
      const path = route.path ?? ''
      if (path === appRoutes.accounting.root) continue
      expect(navPaths.some((g) => path === g || path.startsWith(`${g}/`)), path).toBe(true)
    }
  })

  it('trang chi tiết nhân sự nằm dưới mục Quyền kết nối (gác bằng vpn_access)', () => {
    expect(appRoutes.accounting.vpnPerson(7).startsWith(`${appRoutes.accounting.vpnAccess}/`)).toBe(true)
  })
})
