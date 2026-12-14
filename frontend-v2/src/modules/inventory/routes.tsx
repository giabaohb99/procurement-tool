import { ArrowRightLeft, Boxes, ClipboardCheck, ClipboardList, LayoutDashboard, PackageSearch, Warehouse } from 'lucide-react'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'

/**
 * Phân hệ KHO.
 *
 * Mới có Tồn kho. Nhập xuất và luân chuyển kho vẫn nằm ở bản `frontend` cũ.
 */
export const inventoryModule: ErpModule = {
  id: 'inventory',
  title: 'Kho',
  description: 'Tồn kho, nhập xuất và luân chuyển kho.',
  icon: Boxes,
  path: appRoutes.inventory.root,
  accent: 'bg-amber-500/10 text-amber-600 dark:text-amber-400',
  enabled: true,
  entity: 'inventory',

  nav: [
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
    },
    {
      label: 'Tồn kho',
      path: appRoutes.inventory.stock,
      icon: Warehouse,
      entity: 'inventory',
    },
    {
      label: 'Tồn kho thành phẩm',
      path: appRoutes.inventory.finishedLots,
      icon: PackageSearch,
      entity: 'finished_lot',
    },
    {
      label: 'Phương án dùng tồn kho',
      path: appRoutes.inventory.stockPlans,
      icon: ClipboardCheck,
      entity: 'stock_plan',
    },
    {
      label: 'Danh mục Kho',
      path: appRoutes.inventory.warehouses,
      icon: Warehouse,
      entity: 'warehouse',
    },
    {
      label: 'Phiếu kho',
      path: appRoutes.inventory.stockDocs,
      icon: ClipboardList,
      entity: 'stock_doc',
    },
    {
      label: 'Loại giao dịch kho',
      path: appRoutes.inventory.stockTxnTypes,
      icon: ArrowRightLeft,
      entity: 'warehouse',
    },
  ],

  routes: [
    {
      path: appRoutes.inventory.root,
      lazy: async () => ({
        Component: (await import('./pages/inventory-dashboard-page'))
          .InventoryDashboardPage,
      }),
    },
    {
      path: appRoutes.inventory.stock,
      lazy: async () => ({
        Component: (await import('./pages/inventory-list-page')).InventoryListPage,
      }),
    },
    {
      path: appRoutes.inventory.finishedLots,
      lazy: async () => ({ Component: (await import('./pages/finished-lot-list-page')).FinishedLotListPage }),
    },
    {
      //  `/new` TRƯỚC `/:id`.
      path: appRoutes.inventory.finishedLotNew,
      lazy: async () => ({ Component: (await import('./pages/finished-lot-new-page')).FinishedLotNewPage }),
    },
    {
      path: appRoutes.inventory.finishedLotDetail(':id'),
      lazy: async () => ({ Component: (await import('./pages/finished-lot-page')).FinishedLotPage }),
    },
    {
      path: appRoutes.inventory.stockPlans,
      lazy: async () => ({ Component: (await import('./pages/stock-plan-list-page')).StockPlanListPage }),
    },
    {
      path: appRoutes.inventory.stockPlanDetail(':id'),
      lazy: async () => ({ Component: (await import('./pages/stock-plan-page')).StockPlanPage }),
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
      lazy: async () => ({ Component: (await import('./pages/stock-doc-list-page')).StockDocListPage }),
    },
    {
      //  `/new` TRƯỚC `/:id` — trang lập phiếu dùng chính trang phiếu.
      path: appRoutes.inventory.stockDocNew,
      lazy: async () => ({ Component: (await import('./pages/stock-doc-page')).StockDocPage }),
    },
    {
      path: `${appRoutes.inventory.stockDocs}/:id`,
      lazy: async () => ({ Component: (await import('./pages/stock-doc-page')).StockDocPage }),
    },
    {
      path: appRoutes.inventory.stockTxnTypes,
      lazy: async () => ({ Component: (await import('./pages/stock-txn-type-list-page')).StockTxnTypeListPage }),
    },
    {
      path: appRoutes.inventory.stockTxnTypeNew,
      lazy: async () => ({ Component: (await import('./pages/stock-txn-type-detail-page')).StockTxnTypeDetailPage }),
    },
    {
      path: `${appRoutes.inventory.stockTxnTypes}/:id`,
      lazy: async () => ({ Component: (await import('./pages/stock-txn-type-detail-page')).StockTxnTypeDetailPage }),
    },
  ],
}
