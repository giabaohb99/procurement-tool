import {
  Activity,
  ArrowLeftRight,
  CalendarRange,
  ClipboardList,
  Factory,
  FilePlus2,
  FileText,
  FolderTree,
  Hammer,
  Layers,
  LayoutDashboard,
  ListChecks,
  Package,
  PackageCheck,
  Ruler,
  Shapes,
  ShieldCheck,
  Timer,
  ToggleRight,
  UserCog,
  Users,
} from 'lucide-react'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'

/**
 * Phân hệ SẢN XUẤT.
 *
 * Quản lý danh mục Nhà cung cấp, Sản phẩm & VTBB, Đơn vị tính,
 * Phân loại VTBB/NL và Hợp đồng dùng chung cho toàn hệ thống.
 */
export const productionModule: ErpModule = {
  id: 'production',
  title: 'Sản xuất',
  description: 'Lệnh sản xuất, định mức nguyên liệu và tiến độ.',
  icon: Factory,
  path: appRoutes.production.root,
  accent: 'bg-teal-500/10 text-teal-600 dark:text-teal-400',
  enabled: true,

  nav: [
    {
      label: 'Tổng quan',
      path: appRoutes.production.root,
      icon: LayoutDashboard,
      end: true,
      // Không có quyền đọc khóa nào của phân hệ thì ẩn luôn Tổng quan —
      // cùng luật với Thu mua, xem procurement/routes.tsx.
      entities: ['supplier', 'product', 'unit', 'item_group', 'contract'],
    },
    //  Kế hoạch 261207 P10–P15: điều phối sản xuất gia công (MISA AMIS Sản xuất đặt vào cách DEGO làm — không xưởng, giao NCC
    //  gia công). Trang chi tiết `/:id` ăn theo quyền của mục danh sách (khớp đường dài nhất, `canAccessRoute`).
    {
      label: 'Đơn sản xuất',
      path: appRoutes.production.productionOrders,
      icon: ClipboardList,
      entity: 'production_order',
      group: 'Điều phối sản xuất',
    },
    //  Ba bảng theo dõi + bảng phân công (người chủ chốt 11/12/2026): mỗi màn một mục, ngay dưới Đơn sản xuất.
    {
      label: 'Tiến độ sản xuất',
      path: appRoutes.production.productionProgress,
      icon: Activity,
      entity: 'production_order',
      group: 'Điều phối sản xuất',
    },
    {
      label: 'Tiến độ gia công',
      path: appRoutes.production.batchProgress,
      icon: Timer,
      entity: 'production_order',
      group: 'Điều phối sản xuất',
    },
    {
      label: 'Quản lý nhập kho',
      path: appRoutes.production.stockIn,
      icon: PackageCheck,
      entity: 'production_order',
      group: 'Điều phối sản xuất',
    },
    {
      label: 'Phân công chuyên viên điều phối',
      path: appRoutes.production.coordinatorAssignments,
      icon: UserCog,
      entity: 'production_dispatch',
      group: 'Điều phối sản xuất',
    },
    {
      label: 'Lệnh gia công',
      path: appRoutes.production.outsourceOrders,
      icon: Hammer,
      entity: 'outsource_order',
      //  Trang lập lệnh (mục ẩn bên dưới) vẫn sáng mục này trên menu.
      matchPaths: [appRoutes.production.outsourceOrderNew],
      group: 'Điều phối sản xuất',
    },
    {
      //  Trang lập lệnh đòi quyền LẬP, không chỉ đọc — gõ thẳng URL thiếu quyền thì bị chặn tử tế.
      label: 'Lập lệnh gia công',
      path: appRoutes.production.outsourceOrderNew,
      entity: 'outsource_order',
      action: 'create',
      hidden: true,
      group: 'Điều phối sản xuất',
    },
    {
      label: 'Kiểm tra chất lượng',
      path: appRoutes.production.qcRequests,
      icon: ShieldCheck,
      entity: 'qc_inspection',
      group: 'Điều phối sản xuất',
    },
    {
      label: 'Kế hoạch theo NCC',
      path: appRoutes.production.planning,
      icon: CalendarRange,
      entity: 'production_order',
      group: 'Điều phối sản xuất',
    },
    {
      label: 'Nhà cung cấp',
      path: appRoutes.production.suppliers,
      icon: Users,
      entity: 'supplier',
      group: 'Danh mục',
    },
    {
      label: 'Sản phẩm & Vật tư',
      path: appRoutes.production.products,
      icon: Package,
      entity: 'product',
      group: 'Danh mục',
    },
    {
      label: 'Đơn vị tính',
      path: appRoutes.production.units,
      icon: Ruler,
      entity: 'unit',
      group: 'Danh mục',
    },
    {
      label: 'Phân loại VTBB',
      path: appRoutes.production.itemGroups,
      icon: Layers,
      entity: 'item_group',
      group: 'Danh mục',
    },
    {
      label: 'Hợp đồng',
      path: appRoutes.production.contracts,
      icon: FileText,
      entity: 'contract',
      group: 'Danh mục',
    },
    //  QLSX đợt đầu (kế hoạch 261128): cấu hình mã hàng — mượn quyền `item_group` (xem config).
    {
      label: 'Loại mã',
      path: appRoutes.production.itemCodeTypes,
      icon: Shapes,
      entity: 'item_group',
      group: 'Cấu hình mã hàng',
    },
    {
      label: 'Thuộc tính mã hàng',
      path: appRoutes.production.attributes,
      icon: ListChecks,
      entity: 'item_group',
      group: 'Cấu hình mã hàng',
    },
    {
      label: 'Nhóm VTHH',
      path: appRoutes.production.productGroups,
      icon: FolderTree,
      entity: 'item_group',
      group: 'Cấu hình mã hàng',
    },
    {
      label: 'Trạng thái mã hàng',
      path: appRoutes.production.productStatuses,
      icon: ToggleRight,
      entity: 'item_group',
      group: 'Cấu hình mã hàng',
    },
    {
      label: 'Mã NCC gia công',
      path: appRoutes.production.supplierItemMaps,
      icon: ArrowLeftRight,
      entity: 'supplier_item_map',
      group: 'Cấu hình mã hàng',
    },
    {
      label: 'Khai báo mã mới',
      path: appRoutes.production.itemCodeRequests,
      icon: FilePlus2,
      entity: 'item_code_request',
      group: 'Cấu hình mã hàng',
    },
  ],

  routes: [
    {
      path: appRoutes.production.root,
      lazy: async () => ({
        Component: (await import('./pages/production-dashboard-page'))
          .ProductionDashboardPage,
      }),
    },
    {
      path: appRoutes.production.suppliers,
      lazy: async () => ({
        Component: (await import('./pages/supplier-list-page')).SupplierListPage,
      }),
    },
    {
      path: `${appRoutes.production.suppliers}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/supplier-detail-page')).SupplierDetailPage,
      }),
    },
    {
      path: appRoutes.production.products,
      lazy: async () => ({
        Component: (await import('./pages/product-list-page')).ProductListPage,
      }),
    },
    {
      //  ⚠️ `/new` phải đứng TRƯỚC `/:id`. Trang thêm mới dùng chính trang chi tiết (tự nhận chế độ tạo khi không có `:id`).
      path: appRoutes.production.productNew,
      lazy: async () => ({
        Component: (await import('./pages/product-detail-page')).ProductDetailPage,
      }),
    },
    {
      path: `${appRoutes.production.products}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/product-detail-page')).ProductDetailPage,
      }),
    },
    {
      path: appRoutes.production.units,
      lazy: async () => ({
        Component: (await import('./pages/unit-list-page')).UnitListPage,
      }),
    },
    {
      path: `${appRoutes.production.units}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/unit-detail-page')).UnitDetailPage,
      }),
    },
    {
      path: appRoutes.production.itemGroups,
      lazy: async () => ({
        Component: (await import('./pages/item-group-list-page')).ItemGroupListPage,
      }),
    },
    {
      path: `${appRoutes.production.itemGroups}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/item-group-detail-page')).ItemGroupDetailPage,
      }),
    },
    {
      path: appRoutes.production.itemCodeTypes,
      lazy: async () => ({
        Component: (await import('./pages/item-code-type-list-page')).ItemCodeTypeListPage,
      }),
    },
    {
      path: appRoutes.production.itemCodeTypeNew,
      lazy: async () => ({
        Component: (await import('./pages/item-code-type-detail-page')).ItemCodeTypeDetailPage,
      }),
    },
    {
      path: `${appRoutes.production.itemCodeTypes}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/item-code-type-detail-page')).ItemCodeTypeDetailPage,
      }),
    },
    {
      path: appRoutes.production.attributes,
      lazy: async () => ({
        Component: (await import('./pages/attribute-list-page')).AttributeListPage,
      }),
    },
    {
      path: appRoutes.production.attributeNew,
      lazy: async () => ({
        Component: (await import('./pages/attribute-detail-page')).AttributeDetailPage,
      }),
    },
    {
      path: `${appRoutes.production.attributes}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/attribute-detail-page')).AttributeDetailPage,
      }),
    },
    {
      path: appRoutes.production.productGroups,
      lazy: async () => ({
        Component: (await import('./pages/product-group-list-page')).ProductGroupListPage,
      }),
    },
    {
      path: appRoutes.production.productGroupNew,
      lazy: async () => ({
        Component: (await import('./pages/product-group-detail-page')).ProductGroupDetailPage,
      }),
    },
    {
      path: `${appRoutes.production.productGroups}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/product-group-detail-page')).ProductGroupDetailPage,
      }),
    },
    {
      path: appRoutes.production.productStatuses,
      lazy: async () => ({
        Component: (await import('./pages/product-status-list-page')).ProductStatusListPage,
      }),
    },
    {
      path: appRoutes.production.productStatusNew,
      lazy: async () => ({
        Component: (await import('./pages/product-status-detail-page')).ProductStatusDetailPage,
      }),
    },
    {
      path: `${appRoutes.production.productStatuses}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/product-status-detail-page')).ProductStatusDetailPage,
      }),
    },
    {
      path: appRoutes.production.supplierItemMaps,
      lazy: async () => ({
        Component: (await import('./pages/supplier-item-map-list-page')).SupplierItemMapListPage,
      }),
    },
    {
      //  `/new` TRƯỚC `/:id` — trang thêm mới dùng chính trang chi tiết.
      path: appRoutes.production.supplierItemMapNew,
      lazy: async () => ({
        Component: (await import('./pages/supplier-item-map-detail-page')).SupplierItemMapDetailPage,
      }),
    },
    {
      path: `${appRoutes.production.supplierItemMaps}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/supplier-item-map-detail-page')).SupplierItemMapDetailPage,
      }),
    },
    {
      path: appRoutes.production.itemCodeRequests,
      lazy: async () => ({
        Component: (await import('./pages/item-code-request-list-page')).ItemCodeRequestListPage,
      }),
    },
    {
      //  `/new` TRƯỚC `/:id` — trang lập phiếu dùng chính trang phiếu (tự nhận chế độ lập khi không có `:id`).
      path: appRoutes.production.itemCodeRequestNew,
      lazy: async () => ({
        Component: (await import('./pages/item-code-request-page')).ItemCodeRequestPage,
      }),
    },
    {
      path: `${appRoutes.production.itemCodeRequests}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/item-code-request-page')).ItemCodeRequestPage,
      }),
    },
    {
      path: appRoutes.production.productionOrders,
      lazy: async () => ({
        Component: (await import('./pages/production-order-list-page')).ProductionOrderListPage,
      }),
    },
    {
      path: appRoutes.production.productionOrderDetail(':id'),
      lazy: async () => ({
        Component: (await import('./pages/production-order-detail-page')).ProductionOrderDetailPage,
      }),
    },
    {
      path: appRoutes.production.productionProgress,
      lazy: async () => ({
        Component: (await import('./pages/production-progress-page')).ProductionProgressPage,
      }),
    },
    {
      path: appRoutes.production.batchProgress,
      lazy: async () => ({
        Component: (await import('./pages/production-batch-progress-page')).ProductionBatchProgressPage,
      }),
    },
    {
      path: appRoutes.production.stockIn,
      lazy: async () => ({
        Component: (await import('./pages/production-stock-in-page')).ProductionStockInPage,
      }),
    },
    {
      path: appRoutes.production.coordinatorAssignments,
      lazy: async () => ({
        Component: (await import('./pages/coordinator-assignment-page')).CoordinatorAssignmentPage,
      }),
    },
    {
      path: appRoutes.production.outsourceOrders,
      lazy: async () => ({
        Component: (await import('./pages/outsource-order-list-page')).OutsourceOrderListPage,
      }),
    },
    {
      //  `/new` TRƯỚC `/:id` — react-router khớp theo thứ tự đăng ký.
      path: appRoutes.production.outsourceOrderNew,
      lazy: async () => ({
        Component: (await import('./pages/outsource-order-new-page')).OutsourceOrderNewPage,
      }),
    },
    {
      path: appRoutes.production.outsourceOrderDetail(':id'),
      lazy: async () => ({
        Component: (await import('./pages/outsource-order-detail-page')).OutsourceOrderDetailPage,
      }),
    },
    {
      path: appRoutes.production.qcRequests,
      lazy: async () => ({
        Component: (await import('./pages/qc-request-list-page')).QcRequestListPage,
      }),
    },
    {
      path: appRoutes.production.qcRequestDetail(':id'),
      lazy: async () => ({
        Component: (await import('./pages/qc-request-detail-page')).QcRequestDetailPage,
      }),
    },
    {
      path: appRoutes.production.planning,
      lazy: async () => ({
        Component: (await import('./pages/production-planning-page')).ProductionPlanningPage,
      }),
    },
    {
      path: appRoutes.production.contracts,
      lazy: async () => ({
        Component: (await import('./pages/contract-list-page')).ContractListPage,
      }),
    },
    {
      path: `${appRoutes.production.contracts}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/contract-detail-page')).ContractDetailPage,
      }),
    },
  ],
}
