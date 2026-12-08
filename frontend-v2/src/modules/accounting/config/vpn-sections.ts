import { KeyRound, Laptop, PlugZap, Server } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

import type { PermissionEntity } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'

/** Khóa nội bộ của từng mục trong cụm Phân quyền kết nối. */
export type VpnSectionKey = 'access' | 'servers' | 'devices' | 'sessions'

export interface VpnSection {
  key: VpnSectionKey
  /** Nhãn mục menu, cũng là tiêu đề trang. */
  title: string
  /** Một câu nói màn này để làm gì — hiện ở trang Tổng quan và đầu trang. */
  description: string
  path: string
  icon: LucideIcon
  /** Khóa quyền gác mục menu (đọc `read`). */
  entity: PermissionEntity
}

/** Tên nhóm trên thanh bên — gom bốn mục VPN dưới một tiêu đề. */
export const VPN_NAV_GROUP = 'Phân quyền kết nối'

/**
 * Bốn mục của cụm Phân quyền kết nối (duoc-CR-805) — MỘT chỗ khai, dùng chung cho
 * menu (`routes.tsx`), thẻ ở trang Tổng quan và trang trống của đợt vỏ. Các màn này
 * dời từ web quản trị của dego-ketoan (webvpn.degoholding.vn); nhân sự, phòng ban,
 * công ty và vai trò KHÔNG dời vì ERP đã có sẵn.
 */
export const VPN_SECTIONS: readonly VpnSection[] = [
  {
    key: 'access',
    title: 'Quyền kết nối',
    description: 'Ai được nối VPN tới máy chủ kế toán nào: ma trận nhân viên theo từng máy chủ.',
    path: appRoutes.accounting.vpnAccess,
    icon: KeyRound,
    entity: 'vpn_access',
  },
  {
    key: 'servers',
    title: 'Máy chủ kế toán',
    description: 'Máy chủ phần mềm kế toán: địa chỉ, cổng, trạng thái và pháp nhân / phòng ban được dùng.',
    path: appRoutes.accounting.vpnServers,
    icon: Server,
    entity: 'vpn_server',
  },
  {
    key: 'devices',
    title: 'Thiết bị',
    description: 'Máy tính của nhân viên đã ghi danh vào mạng VPN.',
    path: appRoutes.accounting.vpnDevices,
    icon: Laptop,
    entity: 'vpn_device',
  },
  {
    key: 'sessions',
    title: 'Phiên kết nối',
    description: 'Dòng thời gian của mọi người: kết nối máy chủ, đăng nhập và đăng xuất ứng dụng VPN.',
    path: appRoutes.accounting.vpnSessions,
    icon: PlugZap,
    entity: 'vpn_session',
  },
]

/** Mọi khóa quyền của cụm — gác mục Tổng quan (có một khóa bất kỳ là thấy). */
export const VPN_ENTITIES: PermissionEntity[] = VPN_SECTIONS.map((s) => s.entity)

export function getVpnSection(key: VpnSectionKey): VpnSection {
  const section = VPN_SECTIONS.find((s) => s.key === key)
  if (!section) throw new Error(`Không có mục VPN "${key}"`)
  return section
}
