import { ContactRound, Gauge, ReceiptText, Users } from 'lucide-react'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'

/**
 * Phân hệ CRM (kế hoạch 261207 P8, P9) — tab của Kinh doanh: khách hàng, đơn hàng (màn theo ảnh MISA B1–B3), gửi yêu cầu
 * sản xuất sang Điều phối. Thêm / sửa khách và đơn ở TRANG riêng (sổ `/ui` C-02), trang chi tiết có Trao đổi + Lịch sử
 * ở cột phải (UX-02).
 *
 * Không khai `entity` cấp phân hệ: thẻ mở khi còn MỘT mục hiện được (người chỉ giữ khách hàng vẫn vào được).
 */
export const customerModule: ErpModule = {
  id: 'customer',
  title: 'CRM',
  description: 'Khách hàng, đơn hàng của Kinh doanh, gửi yêu cầu sản xuất.',
  //  09/12/2026: thôi dùng Handshake (nét rối, nhìn lõ ở cỡ thẻ phân hệ) — đổi sang danh thiếp khách hàng.
  icon: ContactRound,
  path: appRoutes.customer.root,
  accent: 'bg-indigo-500/10 text-indigo-600 dark:text-indigo-400',
  enabled: true,
  nav: [
    {
      label: 'Đơn hàng',
      path: appRoutes.customer.orders,
      icon: ReceiptText,
      entity: 'sales_order',
      matchPaths: [appRoutes.customer.orderNew],
    },
    {
      //  Trang lập đơn: đòi quyền tạo, không chỉ quyền xem danh sách (gác khớp đường dài nhất).
      label: 'Lập đơn hàng',
      path: appRoutes.customer.orderNew,
      entity: 'sales_order',
      action: 'create',
      hidden: true,
    },
    {
      label: 'Khách hàng',
      path: appRoutes.customer.customers,
      icon: Users,
      entity: 'customer',
      matchPaths: [appRoutes.customer.customerNew],
    },
    {
      label: 'Thêm khách hàng',
      path: appRoutes.customer.customerNew,
      entity: 'customer',
      action: 'create',
      hidden: true,
    },
    {
      //  Người duyệt đơn (`sales_order.approve`) xem hạn mức; người đọc được Cấu hình (`setting.read`) xem cả bảng — khớp
      //  cổng đọc của máy chủ. Sửa / bỏ hạn mức còn đòi `setting.write` (trang tự khóa ô sửa).
      label: 'Hạn mức duyệt đơn',
      path: appRoutes.customer.approvalLimits,
      icon: Gauge,
      entities: ['sales_order'],
      action: 'approve',
      readEntities: ['setting'],
      group: 'Thiết lập',
    },
  ],
  routes: [
    {
      //  Trang gốc đáp xuống Đơn hàng; người không đọc được đơn (chỉ giữ khách hàng / chỉ xem hạn mức) đáp xuống màn của họ
      //  thay vì trang cấm. Trang gốc không có mục menu nên `ModuleLayout` không chặn nó.
      path: appRoutes.customer.root,
      lazy: async () => ({ Component: (await import('./pages/crm-landing-page')).CrmLandingPage }),
    },
    {
      path: appRoutes.customer.orders,
      lazy: async () => ({ Component: (await import('./pages/sales-order-list-page')).SalesOrderListPage }),
    },
    {
      //  `/new` TRƯỚC `/:id` — trang lập đơn dùng chính trang đơn.
      path: appRoutes.customer.orderNew,
      lazy: async () => ({ Component: (await import('./pages/sales-order-page')).SalesOrderPage }),
    },
    {
      path: `${appRoutes.customer.orders}/:id`,
      lazy: async () => ({ Component: (await import('./pages/sales-order-page')).SalesOrderPage }),
    },
    {
      path: appRoutes.customer.customers,
      lazy: async () => ({ Component: (await import('./pages/customer-list-page')).CustomerListPage }),
    },
    {
      path: appRoutes.customer.customerNew,
      lazy: async () => ({ Component: (await import('./pages/customer-page')).CustomerPage }),
    },
    {
      path: `${appRoutes.customer.customers}/:id`,
      lazy: async () => ({ Component: (await import('./pages/customer-page')).CustomerPage }),
    },
    {
      path: appRoutes.customer.approvalLimits,
      lazy: async () => ({ Component: (await import('./pages/approval-limits-page')).ApprovalLimitsPage }),
    },
  ],
}
