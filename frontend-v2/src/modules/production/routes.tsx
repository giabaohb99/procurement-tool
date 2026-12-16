import { CalendarClock, ClipboardCheck, Factory, FileText, Layers, LayoutDashboard, MapPinCheck, Package, Ruler, Scale, Users } from 'lucide-react'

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
      entities: ['supplier', 'product', 'unit', 'item_group', 'contract', 'supplier_license', 'bom', 'legal_name'],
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
      // Mục menu này là cái GÁC đường (gác điều hướng mặc định mở): thiếu `product.approve` thì không có mục và gõ thẳng bị chặn.
      label: 'Duyệt mã nhà cung cấp',
      path: appRoutes.production.supplierCodeApproval,
      icon: ClipboardCheck,
      entity: 'product',
      action: 'approve',
      group: 'Danh mục',
    },
    {
      //  Mục *Định mức* (duoc-CR-824, đợt 2, B05) cũng là cái GÁC `/production/boms` và `/production/boms/:id` (gác điều hướng mặc định
      //  mở, khớp tiền tố dài nhất): thiếu `bom.read` thì không có mục và gõ thẳng bị chặn. Menu sáng mục này cả khi đang xem một bản.
      label: 'Định mức',
      path: appRoutes.production.boms,
      icon: Layers,
      entity: 'bom',
      group: 'Danh mục',
    },
    {
      //  duoc-CR-824 (đợt 1c): mục này là cái GÁC `/production/legal-names` và `/:id` (gác điều hướng mặc định mở): thiếu `legal_name.read` thì không có mục và gõ thẳng bị chặn.
      label: 'Tên pháp lý',
      path: appRoutes.production.legalNames,
      icon: Scale,
      entity: 'legal_name',
      group: 'Danh mục',
    },
    {
      //  duoc-CR-824 (đợt 2b, B12): tra cứu chỉ đọc; vào được khi có một trong hai quyền (khớp cổng `require_any` của máy chủ).
      label: 'Nơi được phép',
      path: appRoutes.production.allowedProcessors,
      icon: MapPinCheck,
      entities: ['bom', 'legal_name'],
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
    {
      //  bao-CR-818: phòng Sản xuất (giấy phép) hoặc người đọc hợp đồng đều xem được; máy chủ trả phần nào theo quyền nấy.
      label: 'Hạn giấy tờ nơi gia công',
      path: appRoutes.production.processorDocuments,
      icon: CalendarClock,
      entities: ['supplier_license', 'contract'],
      group: 'Danh mục',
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
      path: `${appRoutes.production.products}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/product-detail-page')).ProductDetailPage,
      }),
    },
    {
      path: appRoutes.production.boms,
      lazy: async () => ({
        Component: (await import('./pages/bom-list-page')).BomListPage,
      }),
    },
    {
      //  Đường tĩnh `/boms/compare` đứng trước `/boms/:id` cho dễ đọc; router tự xếp đường tĩnh trên đường có tham số.
      path: appRoutes.production.bomCompare,
      lazy: async () => ({
        Component: (await import('./pages/bom-compare-page')).BomComparePage,
      }),
    },
    {
      path: appRoutes.production.allowedProcessors,
      lazy: async () => ({
        Component: (await import('./pages/allowed-processor-page')).AllowedProcessorPage,
      }),
    },
    {
      path: `${appRoutes.production.boms}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/bom-detail-page')).BomDetailPage,
      }),
    },
    {
      path: appRoutes.production.legalNames,
      lazy: async () => ({
        Component: (await import('./pages/legal-name-list-page')).LegalNameListPage,
      }),
    },
    {
      path: `${appRoutes.production.legalNames}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/legal-name-detail-page')).LegalNameDetailPage,
      }),
    },
    {
      path: appRoutes.production.supplierCodeApproval,
      lazy: async () => ({
        Component: (await import('./pages/supplier-code-approval-page')).SupplierCodeApprovalPage,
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
    {
      path: appRoutes.production.processorDocuments,
      lazy: async () => ({
        Component: (await import('./pages/processor-documents-page')).ProcessorDocumentsPage,
      }),
    },
  ],
}
