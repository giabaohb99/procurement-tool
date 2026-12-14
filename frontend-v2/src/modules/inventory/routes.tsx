import {
  BookOpenText,
  Boxes,
  ClipboardList,
  FileSpreadsheet,
  Layers,
  LayoutDashboard,
  PackageCheck,
  PackageSearch,
  Warehouse,
} from 'lucide-react'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'
import { ProductionStockRedirect } from './components/production-stock-redirect'

/**
 * Phân hệ KHO.
 *
 * Bốn nhóm menu (plan mục 5 của `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/`, bao-CR-810 phần B). Chỉ đưa
 * màn đã có; Hàng đang vận chuyển, Kiểm kê, Chốt sổ tháng, Nhật ký kho thêm khi có màn (A1 chọn phương án A, 14/12/2026):
 * - *Việc hằng ngày*: nhận hàng theo ĐMH (khóa `goods_receipt`), phiếu kho (khóa `stock_doc`).
 * - *Tồn kho*: kho tổng, tồn kho, mục ẩn chi tiết một mã (khóa `stock`).
 * - *Kiểm soát*: báo cáo kho (khóa `stock`); sổ giao dịch ẩn khỏi menu (D1), mở từ nút ở màn 2.
 * - *Thiết lập*: danh mục kho (khóa `warehouse`).
 * Hai màn tồn theo Thu mua (khóa `inventory`) ẩn khỏi menu, giữ route và chốt quyền.
 *
 * KHÔNG khai `entity` cấp phân hệ: phân hệ mở cho bốn khóa khác nhau, `canOpenModule` đếm mục menu còn hiện.
 */
export const inventoryModule: ErpModule = {
  id: 'inventory',
  title: 'Kho',
  description: 'Phiếu kho, tồn kho sản xuất và tồn theo Thu mua.',
  icon: Boxes,
  path: appRoutes.inventory.root,
  accent: 'bg-amber-500/10 text-amber-600 dark:text-amber-400',
  enabled: true,

  nav: [
    {
      //  Thủ kho nhận hàng theo ĐMH (bao-CR-810): danh sách `/inventory/receiving` và chi tiết `/:poId` (tiền tố khớp nên
      //  cùng chốt quyền). Không thêm khóa quyền mới: `goods_receipt.read`.
      label: 'Nhận hàng theo ĐMH',
      path: appRoutes.inventory.receiving,
      icon: PackageCheck,
      entity: 'goods_receipt',
      group: 'Việc hằng ngày',
    },
    {
      //  Kiểm kê bản nhẹ là một loại phiếu trong Phiếu kho (phiếu điều chỉnh có số đếm), không có mục menu riêng.
      label: 'Phiếu kho',
      path: appRoutes.inventory.stockDocs,
      icon: ClipboardList,
      entity: 'stock_doc',
      group: 'Việc hằng ngày',
    },
    {
      //  Màn 3 (bao-CR-810 phần C): kho tổng, mỗi kho vật lý một cột.
      label: 'Kho tổng',
      path: appRoutes.inventory.totalStock,
      icon: Layers,
      entity: 'stock',
      group: 'Tồn kho',
    },
    {
      //  Màn 8 (bao-CR-810 phần C), thay màn Tồn kho sản xuất cũ. Màn 7 Chi tiết một mã (`/inventory/items/:code`) không lên
      //  menu, mở từ mã ở màn 2, 3, 8 — `matchPaths` cho nó cùng chốt quyền `stock.read` và làm sáng mục này.
      label: 'Tồn kho',
      path: appRoutes.inventory.stockLookup,
      icon: PackageSearch,
      entity: 'stock',
      //  Màn tồn theo Thu mua cũ (`/inventory/stock`) đã rời menu: mở nó thì mục này sáng.
      matchPaths: [appRoutes.inventory.stockItems, appRoutes.inventory.stock],
      group: 'Tồn kho',
    },
    {
      label: 'Chi tiết một mã',
      path: appRoutes.inventory.stockItems,
      entity: 'stock',
      hidden: true,
      group: 'Tồn kho',
    },
    {
      //  M6: danh sách báo cáo và từng báo cáo `/inventory/reports/:code` (tiền tố khớp nên cùng chốt quyền). Sổ giao dịch
      //  (KB02) là một báo cáo: mở nó thì mục này sáng.
      label: 'Báo cáo kho',
      path: appRoutes.inventory.stockReports,
      icon: FileSpreadsheet,
      entity: 'stock',
      matchPaths: [appRoutes.inventory.ledger],
      group: 'Kiểm soát',
    },
    {
      //  M5 = báo cáo KB02 mở sẵn. Rời menu theo D1 (tệp 05 bản 0.3, A1 chốt 14/12/2026), vào từ nút *Sổ giao dịch* ở màn 2;
      //  giữ route và chốt quyền `stock`. Khác mục *Nhật ký kho* của plan (ai làm gì, khi nào), chưa có màn.
      label: 'Sổ giao dịch',
      path: appRoutes.inventory.ledger,
      icon: BookOpenText,
      entity: 'stock',
      hidden: true,
      group: 'Kiểm soát',
    },
    {
      label: 'Danh mục kho',
      path: appRoutes.inventory.warehouses,
      icon: Warehouse,
      entity: 'warehouse',
      group: 'Thiết lập',
    },
    {
      //  Hai màn tồn theo Thu mua: bỏ khỏi menu (bao-CR-810 phần B, A1 chốt 14/12/2026) nhưng GIỮ route và chốt quyền
      //  `inventory`; `hidden` để gõ thẳng URL vẫn bị chặn tử tế (xem `NavItem.hidden`).
      //  ⚠️ ĐÚNG MỘT KHÓA `inventory` (bao-CR-380, 11/09/2026): trang Tổng quan đòi đúng `inventory.read`; người chỉ giữ
      //  danh mục kho được `ModuleLayout` đẩy thẳng tới *Danh mục kho* — xem `firstAccessibleNavPath`.
      label: 'Tổng quan',
      path: appRoutes.inventory.root,
      icon: LayoutDashboard,
      end: true,
      entity: 'inventory',
      hidden: true,
      group: 'Tồn theo Thu mua',
    },
    {
      label: 'Tồn kho theo Thu mua',
      path: appRoutes.inventory.stock,
      icon: Warehouse,
      entity: 'inventory',
      hidden: true,
      group: 'Tồn theo Thu mua',
    },
  ],

  routes: [
    {
      path: appRoutes.inventory.root,
      lazy: async () => ({
        Component: (await import('./pages/inventory-dashboard-page')).InventoryDashboardPage,
      }),
    },
    {
      path: appRoutes.inventory.stock,
      lazy: async () => ({
        Component: (await import('./pages/inventory-list-page')).InventoryListPage,
      }),
    },
    {
      path: appRoutes.inventory.warehouses,
      lazy: async () => ({
        Component: (await import('./pages/warehouse-list-page')).WarehouseListPage,
      }),
    },
    {
      path: `${appRoutes.inventory.warehouses}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/warehouse-detail-page')).WarehouseDetailPage,
      }),
    },
    {
      path: appRoutes.inventory.stockDocs,
      lazy: async () => ({
        Component: (await import('./pages/stock-doc-list-page')).StockDocListPage,
      }),
    },
    {
      //  Cùng một trang cho lập mới (`/new?type=`) và mở phiếu có sẵn (`/:id`) — trang tự nhận ra chế độ.
      path: `${appRoutes.inventory.stockDocs}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/stock-doc-detail-page')).StockDocDetailPage,
      }),
    },
    {
      path: appRoutes.inventory.receiving,
      lazy: async () => ({
        Component: (await import('./pages/receiving-list-page')).ReceivingListPage,
      }),
    },
    {
      path: `${appRoutes.inventory.receiving}/:poId`,
      lazy: async () => ({
        Component: (await import('./pages/receiving-detail-page')).ReceivingDetailPage,
      }),
    },
    {
      //  Màn Tồn kho sản xuất cũ đã thay bằng màn 8 (bao-CR-810 phần C); giữ đường để link cũ, dấu trang không chết.
      path: appRoutes.inventory.productionStock,
      element: <ProductionStockRedirect />,
    },
    {
      //  Màn 3 Kho tổng (bao-CR-810 phần C).
      path: appRoutes.inventory.totalStock,
      lazy: async () => ({
        Component: (await import('./pages/total-stock-page')).TotalStockPage,
      }),
    },
    {
      //  Màn 8 Tồn kho, thay màn Tồn kho sản xuất cũ (bao-CR-810 phần C).
      path: appRoutes.inventory.stockLookup,
      lazy: async () => ({
        Component: (await import('./pages/stock-lookup-page')).StockLookupPage,
      }),
    },
    {
      //  Màn 7 Chi tiết một mã (thay màn Thẻ kho), `?site_id=` chọn kho vật lý, bỏ trống là Kho tổng.
      path: `${appRoutes.inventory.stockItems}/:productCode`,
      lazy: async () => ({
        Component: (await import('./pages/stock-item-page')).StockItemPage,
      }),
    },
    {
      path: appRoutes.inventory.ledger,
      lazy: async () => ({
        Component: (await import('./pages/stock-report-page')).StockLedgerPage,
      }),
    },
    {
      path: appRoutes.inventory.stockReports,
      lazy: async () => ({
        Component: (await import('./pages/stock-report-list-page')).StockReportListPage,
      }),
    },
    {
      path: `${appRoutes.inventory.stockReports}/:code`,
      lazy: async () => ({
        Component: (await import('./pages/stock-report-page')).StockReportPage,
      }),
    },
  ],
}
