import { Calculator, LayoutDashboard } from 'lucide-react'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'
import { VPN_ENTITIES, VPN_NAV_GROUP, VPN_SECTIONS } from './config/vpn-sections'

/**
 * Phân hệ KẾ TOÁN (duoc-CR-805).
 *
 * Cụm đầu tiên là **Phân quyền kết nối**: dời hệ cấp quyền VPN NetBird của
 * dego-ketoan (nhân viên nối vào máy chủ phần mềm kế toán) vào ERP. Kế hoạch đủ
 * năm phase ở `doc/erp/ke-toan/plans/261205-vo-phan-he-ke-toan-duoc-cr-805/`;
 * đợt này là vỏ — bốn mục mở ra trang trống.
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
    //  Đợt vỏ: bốn mục dùng chung một trang trống. P4 thay từng route bằng màn thật.
    ...VPN_SECTIONS.map((s) => ({
      path: s.path,
      lazy: async () => {
        const { VpnPlaceholderPage } = await import('./pages/vpn-placeholder-page')
        return { element: <VpnPlaceholderPage section={s.key} /> }
      },
    })),
  ],
}
