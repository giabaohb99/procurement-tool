import { Calculator, LayoutDashboard } from 'lucide-react'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'
import { VPN_ENTITIES, VPN_NAV_GROUP, VPN_SECTIONS } from './config/vpn-sections'

/**
 * Phân hệ KẾ TOÁN (duoc-CR-805).
 *
 * Cụm đầu tiên là **Phân quyền kết nối**: dời hệ cấp quyền VPN NetBird của
 * dego-ketoan (nhân viên nối vào máy chủ phần mềm kế toán) vào ERP. Kế hoạch đủ
 * năm phase ở `doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/`.
 * Bốn màn hiện CHỈ XEM bản gương đồng bộ từ webvpn (bên chính).
 *
 * Tách riêng khỏi phân hệ Tài chính (Công nợ, YCTT): anh Được chốt 05/12/2026.
 * Không khai `entity` ở tầng module: gác theo TỪNG mục, giống Tài chính.
 */
export const accountingModule: ErpModule = {
  id: 'accounting',
  title: 'Kế toán',
  description: 'Phân quyền kết nối máy chủ kế toán.',
  icon: Calculator,
  path: appRoutes.accounting.root,
  accent: 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400',
  enabled: true,

  nav: [
    {
      label: 'Tổng quan',
      path: appRoutes.accounting.root,
      icon: LayoutDashboard,
      end: true,
      entities: VPN_ENTITIES,
    },
    ...VPN_SECTIONS.map((s) => ({
      label: s.title,
      path: s.path,
      icon: s.icon,
      entity: s.entity,
      group: VPN_NAV_GROUP,
    })),
  ],

  routes: [
    {
      path: appRoutes.accounting.root,
      lazy: async () => ({
        Component: (await import('./pages/accounting-dashboard-page')).AccountingDashboardPage,
      }),
    },
    //  Bản CHỈ XEM bản gương webvpn (07/12/2026). Sửa vẫn làm ở webvpn tới khi có chiều ERP gửi sang.
    {
      path: appRoutes.accounting.vpnAccess,
      lazy: async () => ({ Component: (await import('./pages/vpn-access-page')).VpnAccessPage }),
    },
    //  Chi tiết một nhân sự: nằm DƯỚI `vpnAccess` nên mục menu Quyền kết nối gác luôn (khớp tiền tố dài nhất).
    {
      path: appRoutes.accounting.vpnPerson(':remoteUserId'),
      lazy: async () => ({ Component: (await import('./pages/vpn-person-detail-page')).VpnPersonDetailPage }),
    },
    {
      path: appRoutes.accounting.vpnServers,
      lazy: async () => ({ Component: (await import('./pages/vpn-server-list-page')).VpnServerListPage }),
    },
    //  Chi tiết máy chủ theo trang chi tiết webvpn (Thông tin · Phạm vi truy cập · Tên miền), anh Được 07/12/2026.
    {
      path: appRoutes.accounting.vpnServer(':serverId'),
      lazy: async () => ({ Component: (await import('./pages/vpn-server-detail-page')).VpnServerDetailPage }),
    },
    {
      path: appRoutes.accounting.vpnDevices,
      lazy: async () => ({ Component: (await import('./pages/vpn-device-list-page')).VpnDeviceListPage }),
    },
    {
      path: appRoutes.accounting.vpnSessions,
      //  Phiên kết nối = dòng thời gian Hoạt động khuôn webvpn (anh Được 07/12/2026: một màn thôi, thay bảng phiên cũ).
      lazy: async () => ({ Component: (await import('./pages/vpn-activity-page')).VpnActivityPage }),
    },
  ],
}
