import {
  BookOpenText,
  Boxes,
  ClipboardList,
  Container,
  FileSpreadsheet,
  Layers,
  ListTree,
  PackageCheck,
  PackageSearch,
  Ruler,
  ScanLine,
  Warehouse,
} from 'lucide-react'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'
import { StockLookupRedirect } from './components/stock-lookup-redirect'

/**
 * Phân hệ KHO.
 *
 * Bốn nhóm menu (plan mục 5 của `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/`, bao-CR-810 phần B). Chỉ đưa
 * màn đã có; Hàng đang vận chuyển, Kiểm kê, Chốt sổ tháng, Nhật ký kho thêm khi có màn (A1 chọn phương án A, 14/12/2026):
 * - *Việc hằng ngày*: nhận hàng theo ĐMH (khóa `goods_receipt`), phiếu kho (khóa `stock_doc`).
 * - *Tồn kho*: kho tổng, tồn kho, mục ẩn chi tiết một mã (khóa `stock`).
 * - *Kiểm soát*: báo cáo kho (khóa `stock`); sổ giao dịch ẩn khỏi menu (D1), mở từ nút ở màn 2.
 * - *Thiết lập*: danh mục kho, loại nhập xuất (khóa `warehouse`).
 *
 * Nhóm *Tồn theo Thu mua* cũ (khóa `inventory`: trang Tổng quan `/inventory` và Tồn kho `/inventory/stock`) đã GỠ HẲN
 * ngày 21/12/2026 theo chốt của chủ dự án: tồn sẽ nạp lại vào sổ kho mới từ lịch sử nhập kho. `/inventory/stock` chuyển
 * sang màn 8 Tồn kho; gốc `/inventory` không còn trang riêng, đáp xuống màn đầu tiên người này xem được
 * (`ModuleLandingRedirect`). Người chỉ có `inventory` (không khóa nào khác ở đây) nay không vào được phân hệ Kho.
 * API `/api/inventory` vẫn giữ cho giao diện v1 (`frontend/`).
 *
 * KHÔNG khai `entity` cấp phân hệ: phân hệ mở cho năm khóa khác nhau, `canOpenModule` đếm mục menu còn hiện.
 */
export const inventoryModule: ErpModule = {
  id: 'inventory',
  title: 'Kho',
  description: 'Nhận hàng, phiếu kho, tồn kho và báo cáo kho.',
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
      //  Đường cũ `/inventory/serials` (màn Số seri gỡ 24/12/2026) chỉ chuyển đi, nằm dưới mục này.
      matchPaths: [appRoutes.inventory.stockItems, appRoutes.inventory.stockSerials],
      group: 'Tồn kho',
    },
    {
      //  Màn Lô hàng (plan 261229 mục 3.1): mỗi lô một dòng; trang một lô `/inventory/lots/:id` cùng chốt `stock.read` theo tiền tố.
      label: 'Lô hàng',
      path: appRoutes.inventory.stockLots,
      icon: Container,
      entity: 'stock',
      group: 'Tồn kho',
    },
    {
      //  duoc-CR-906: quét QR, mã vạch hay số seri để xem nhanh tồn của một mã, dùng khi đi kiểm kho bằng điện thoại.
      label: 'Quét mã',
      path: appRoutes.inventory.stockScan,
      icon: ScanLine,
      entity: 'stock',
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
      //  Mã chưa có đơn vị tồn (plan 261224 gợi ý đơn vị bản 0.4 mục 3.2): hiện khi có `product.write` HOẶC đọc được
      //  `stock`. Không mở cho một mình `product.read` (vai Nhân sự của mọi nhân viên có khóa đó để lập YCMH). Nút Ghi
      //  cần `product.write`, Nhập Excel cần `product.import`: trang tự ẩn.
      label: 'Mã chưa có đơn vị',
      path: appRoutes.inventory.unitSuggestions,
      icon: Ruler,
      entities: ['product'],
      action: 'write',
      readEntities: ['stock'],
      group: 'Tồn kho',
    },
    {
      //  Màn Số seri đã gỡ khỏi menu (chủ dự án chốt 24/12/2026): tra seri bằng ô tìm Tồn kho và khối Số seri ở chi tiết mã. Giữ
      //  mục ẩn để đường cũ `/inventory/serials` vẫn gác `stock.read` rồi chuyển đi (`StockSerialsRedirect`).
      label: 'Số seri',
      path: appRoutes.inventory.stockSerials,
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
      label: 'Loại nhập xuất',
      path: appRoutes.inventory.stockReasons,
      icon: ListTree,
      entity: 'warehouse',
      group: 'Thiết lập',
    },
  ],

  routes: [
    {
      //  Gốc phân hệ không có trang riêng (trang Tổng quan cũ gỡ 21/12/2026): đáp xuống màn đầu tiên xem được. Nạp
      //  `lazy` để không import tĩnh vòng `module-registry` -> tệp này -> `module-registry`.
      path: appRoutes.inventory.root,
      lazy: async () => ({
        Component: (await import('@/app/router/module-landing-redirect')).ModuleLandingRedirect,
      }),
    },
    {
      //  Màn Tồn kho theo Thu mua cũ (gỡ 21/12/2026): giữ đường để chuông, link, dấu trang cũ sang màn 8.
      path: appRoutes.inventory.stock,
      element: <StockLookupRedirect />,
    },
    {
      //  Màn 1 Danh mục kho (bao-CR-810 phần B, tệp 05 mục 4.1): Kho tổng ghim đầu, kho hệ thống ghim cuối, mỗi kho vật lý
      //  bày các kho con. Thay màn danh sách kho cũ.
      path: appRoutes.inventory.warehouses,
      lazy: async () => ({
        Component: (await import('./pages/warehouse-site-list-page')).WarehouseSiteListPage,
      }),
    },
    {
      //  Danh mục Loại nhập xuất (bao-CR-810 plan 261219 mục 11): sửa ngăn đi / ngăn đến trong hộp chi tiết của dòng.
      path: appRoutes.inventory.stockReasons,
      lazy: async () => ({
        Component: (await import('./pages/stock-reason-list-page')).StockReasonListPage,
      }),
    },
    {
      //  Màn 2 Chi tiết kho vật lý (bao-CR-810 phần B, tệp 05 mục 4.2): ba thẻ, năm ô số, bảng tồn mỗi kho con một cột.
      //  Thay màn chi tiết kho cũ; nhóm Thủ kho cũ mở từ nút *Gán thủ kho* ở thẻ Thông tin chung (D9).
      path: `${appRoutes.inventory.warehouses}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/warehouse-site-detail-page')).WarehouseSiteDetailPage,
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
      element: <StockLookupRedirect />,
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
      //  Màn Lô hàng (plan 261229 mục 3.1, 3.2).
      path: appRoutes.inventory.stockLots,
      lazy: async () => ({
        Component: (await import('./pages/stock-lot-list-page')).StockLotListPage,
      }),
    },
    {
      path: `${appRoutes.inventory.stockLots}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/stock-lot-detail-page')).StockLotDetailPage,
      }),
    },
    {
      path: appRoutes.inventory.stockScan,
      lazy: async () => ({
        Component: (await import('./pages/stock-scan-page')).StockScanPage,
      }),
    },
    {
      //  Mã chưa có đơn vị (plan 261224 gợi ý đơn vị).
      path: appRoutes.inventory.unitSuggestions,
      lazy: async () => ({
        Component: (await import('./pages/unit-suggestion-page')).UnitSuggestionPage,
      }),
    },
    {
      //  Đường cũ của màn Số seri (gỡ 24/12/2026): chuyển sang chi tiết mã khi seri ra đúng một mã, không thì sang Tồn kho.
      path: appRoutes.inventory.stockSerials,
      lazy: async () => ({
        Component: (await import('./components/stock-serials-redirect')).StockSerialsRedirect,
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
