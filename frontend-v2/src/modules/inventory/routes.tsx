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
 * Ba nhóm menu (mục 2 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`, bao-CR-810):
 * - *Kho sản xuất*: phiếu kho, nhận hàng theo ĐMH (khóa `goods_receipt`, tài liệu Kho 03), tồn kho, sổ giao dịch, báo cáo
 *   kho theo sổ kho sản xuất (khóa `stock_doc`, `stock`).
 * - *Thiết lập*: danh mục kho (khóa `warehouse`).
 * - *Tồn theo Thu mua*: hai màn tồn cũ, không đổi (khóa `inventory`).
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
      label: 'Phiếu kho',
      path: appRoutes.inventory.stockDocs,
      icon: ClipboardList,
      entity: 'stock_doc',
      group: 'Kho sản xuất',
    },
    {
      //  Thủ kho nhận hàng theo ĐMH (bao-CR-810): danh sách `/inventory/receiving` và chi tiết `/:poId` (tiền tố khớp nên
      //  cùng chốt quyền). Không thêm khóa quyền mới: `goods_receipt.read`.
      label: 'Nhận hàng theo ĐMH',
      path: appRoutes.inventory.receiving,
      icon: PackageCheck,
      entity: 'goods_receipt',
      group: 'Kho sản xuất',
    },
    {
      //  Màn 3 (bao-CR-810 phần C): kho định danh, mỗi kho vật lý một cột.
      label: 'Kho tổng',
      path: appRoutes.inventory.totalStock,
      icon: Layers,
      entity: 'stock',
      group: 'Kho sản xuất',
    },
    {
      //  Màn 8 (bao-CR-810 phần C), thay màn Tồn kho sản xuất cũ. Màn 7 Chi tiết một mã (`/inventory/items/:code`) không lên
      //  menu, mở từ mã ở màn 2, 3, 8 — `matchPaths` cho nó cùng chốt quyền `stock.read` và làm sáng mục này.
      label: 'Tồn kho',
      path: appRoutes.inventory.stockLookup,
      icon: PackageSearch,
      entity: 'stock',
      matchPaths: [appRoutes.inventory.stockItems],
      group: 'Kho sản xuất',
    },
    {
      label: 'Chi tiết một mã',
      path: appRoutes.inventory.stockItems,
      entity: 'stock',
      hidden: true,
      group: 'Kho sản xuất',
    },
    {
      //  M5 = báo cáo KB02 mở sẵn (bao-CR-810), mục menu riêng như sơ đồ mục 2 tệp 05.
      label: 'Sổ giao dịch',
      path: appRoutes.inventory.ledger,
      icon: BookOpenText,
      entity: 'stock',
      group: 'Kho sản xuất',
    },
    {
      //  M6: danh sách báo cáo và từng báo cáo `/inventory/reports/:code` (tiền tố khớp nên cùng chốt quyền).
      label: 'Báo cáo kho',
      path: appRoutes.inventory.stockReports,
      icon: FileSpreadsheet,
      entity: 'stock',
      group: 'Kho sản xuất',
    },
    {
      label: 'Danh mục Kho',
      path: appRoutes.inventory.warehouses,
      icon: Warehouse,
      entity: 'warehouse',
      group: 'Thiết lập',
    },
    {
      label: 'Tổng quan',
      path: appRoutes.inventory.root,
      icon: LayoutDashboard,
      end: true,
      //  ⚠️ ĐÚNG MỘT KHÓA `inventory` (bao-CR-380, 11/09/2026). Trước đó mục này
      //  khai `entities: ['inventory', 'warehouse']` — hiện khi có BẤT KỲ khóa
      //  nào — trong khi trang Tổng quan bên trong lại đòi đúng `inventory.read`.
      //  Hai luật lệch nhau nên người chỉ có `warehouse.read` được menu mời vào
      //  rồi trang đóng cửa bằng một ô đỏ; khách bắt đúng ca này trên dev.
      //  Trang nói về SỐ LIỆU TỒN KHO, nên khóa của nó là `inventory`. Người chỉ
      //  giữ danh mục kho không mất gì: `ModuleLayout` đẩy họ thẳng tới *Danh mục
      //  Kho* — xem `firstAccessibleNavPath`.
      entity: 'inventory',
      group: 'Tồn theo Thu mua',
    },
    {
      label: 'Tồn kho',
      path: appRoutes.inventory.stock,
      icon: Warehouse,
      entity: 'inventory',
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
