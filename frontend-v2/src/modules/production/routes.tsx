import { CalendarClock, ClipboardCheck, ClipboardList, Factory, FileText, History, Layers, LayoutDashboard, MapPinCheck, Package, PackagePlus, Ruler, Scale, SearchCheck, SlidersHorizontal, Tag, Users } from 'lucide-react'

import { Navigate } from 'react-router-dom'

import type { ErpModule } from '@/app/router/module-definition'
import { appRoutes } from '@/shared/constants/app-routes'

import { productionOrderNav, productionOrderRoutes } from '@/modules/production-order/nav'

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
      //  duoc-CR-915 (B07, B09, B16): mục này là cái GÁC `/production/product-reports`. Từng tab gác thêm trong trang và ở máy chủ.
      //  Đứng ngay dưới *Tổng quan*, ngoài mọi nhóm, để vào phân hệ là thấy (người chủ chốt 26/12/2026).
      label: 'Báo cáo sản phẩm',
      path: appRoutes.production.productReports,
      icon: ClipboardList,
      entities: ['product', 'bom'],
    },
    //  Yêu cầu / Đơn hàng / Tiến độ sản xuất (thư mục production-order, plan 261225): nhóm menu *Đơn hàng*.
    ...productionOrderNav,
    //  Bốn cụm theo việc người dùng làm (người chủ yêu cầu 28/12/2026): Sản phẩm, Nhà cung cấp, Pháp lý, rồi Danh mục nền ít đụng để cuối.
    {
      label: 'Sản phẩm & Vật tư',
      path: appRoutes.production.products,
      icon: Package,
      //  Màn *Mã nhà cung cấp* ẩn khỏi menu; mở bằng đường dẫn thì mục này sáng.
      matchPaths: [appRoutes.production.supplierCodes],
      entity: 'product',
      group: 'Sản phẩm',
    },
    {
      //  duoc-CR-915 (B02): mục này là cái GÁC `/production/product-finder` (gác điều hướng mặc định mở).
      label: 'Tra theo thuộc tính',
      path: appRoutes.production.productFinder,
      icon: SearchCheck,
      entity: 'product',
      group: 'Sản phẩm',
    },
    {
      //  Mục *Định mức* (duoc-CR-824, đợt 2, B05) cũng là cái GÁC `/production/boms` và `/production/boms/:id` (gác điều hướng mặc định
      //  mở, khớp tiền tố dài nhất): thiếu `bom.read` thì không có mục và gõ thẳng bị chặn. Menu sáng mục này cả khi đang xem một bản.
      label: 'Định mức',
      path: appRoutes.production.boms,
      icon: Layers,
      entity: 'bom',
      group: 'Sản phẩm',
    },
    {
      //  duoc-CR-915 (B15): mục này là cái GÁC `/production/product-logs`, đứng cuối nhóm Sản phẩm. Máy chủ trả dòng của đối tượng nào người xem đọc được.
      label: 'Nhật ký sản phẩm',
      path: appRoutes.production.productLogs,
      icon: History,
      entities: ['product_history', 'product', 'bom', 'legal_name'],
      group: 'Sản phẩm',
    },
    {
      label: 'Nhà cung cấp',
      path: appRoutes.production.suppliers,
      icon: Users,
      entity: 'supplier',
      group: 'Nhà cung cấp',
    },
    {
      //  Mã nhà cung cấp (duoc-CR-824, B13) gộp màn Duyệt của CR-817. Mục menu là cái GÁC `/production/supplier-codes` và đường cũ `/pending`
      //  (gác điều hướng mặc định mở, khớp tiền tố): thiếu `product_supplier_code.read` thì không có mục và gõ thẳng bị chặn.
      //  Nút Duyệt trong màn vẫn gác `product_supplier_code.approve` riêng.
      label: 'Mã nhà cung cấp',
      path: appRoutes.production.supplierCodes,
      icon: ClipboardCheck,
      entity: 'product_supplier_code',
      //  Ẩn khỏi menu (người chủ yêu cầu 28/12/2026); giữ mục khai báo vì nó gác quyền của đường này.
      hidden: true,
      group: 'Nhà cung cấp',
    },
    {
      label: 'Hợp đồng',
      path: appRoutes.production.contracts,
      icon: FileText,
      entity: 'contract',
      group: 'Nhà cung cấp',
    },
    {
      //  duoc-CR-824 (đợt 1c): mục này là cái GÁC `/production/legal-names` và `/:id` (gác điều hướng mặc định mở): thiếu `legal_name.read` thì không có mục và gõ thẳng bị chặn.
      label: 'Tên pháp lý',
      path: appRoutes.production.legalNames,
      icon: Scale,
      entity: 'legal_name',
      group: 'Pháp lý',
    },
    {
      //  duoc-CR-824 (đợt 2b, B12): tra cứu chỉ đọc; vào được khi có một trong hai quyền (khớp cổng `require_any` của máy chủ).
      label: 'Nơi gia công được phép',
      path: appRoutes.production.allowedProcessors,
      icon: MapPinCheck,
      entities: ['bom', 'legal_name'],
      group: 'Pháp lý',
    },
    {
      //  bao-CR-818: phòng Sản xuất (giấy phép) hoặc người đọc hợp đồng đều xem được; máy chủ trả phần nào theo quyền nấy.
      label: 'Hạn giấy tờ nơi gia công',
      path: appRoutes.production.processorDocuments,
      icon: CalendarClock,
      entities: ['supplier_license', 'contract'],
      group: 'Pháp lý',
    },
    {
      label: 'Phân loại hàng',
      path: appRoutes.production.itemGroups,
      icon: Layers,
      entity: 'item_group',
      group: 'Danh mục',
    },
    {
      //  duoc-CR-886: mục này là cái GÁC `/production/attributes` và `/:id`. Sửa từ điển cần thêm `product.approve` (gác ở từng nút).
      label: 'Thuộc tính sản phẩm',
      path: appRoutes.production.attributes,
      icon: SlidersHorizontal,
      entity: 'product',
      group: 'Danh mục',
    },
    {
      //  duoc-CR-915: mục này là cái GÁC `/production/product-brands` và `/:id`. Khác danh mục Bộ phận đặt hàng của Thu mua.
      label: 'Thương hiệu hàng hóa',
      path: appRoutes.production.productBrands,
      icon: Tag,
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
      //  duoc-CR-924: mục này là cái GÁC `/production/waste-sets` và `/:id`. Sửa cần thêm `bom.write` (gác ở từng nút).
      label: 'Bộ hao hụt',
      path: appRoutes.production.wasteSets,
      icon: PackagePlus,
      entity: 'bom',
      group: 'Danh mục',
    },
  ],

  routes: [
    ...productionOrderRoutes,
    {
      path: appRoutes.production.productReports,
      lazy: async () => ({
        Component: (await import('./pages/product-report-page')).ProductReportPage,
      }),
    },
    {
      path: appRoutes.production.productLogs,
      lazy: async () => ({
        Component: (await import('./pages/product-log-page')).ProductLogPage,
      }),
    },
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
      path: appRoutes.production.supplierNew,
      lazy: async () => ({
        Component: (await import('./pages/supplier-create-page')).SupplierCreatePage,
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
      path: appRoutes.production.productFinder,
      lazy: async () => ({
        Component: (await import('./pages/product-finder-page')).ProductFinderPage,
      }),
    },
    {
      path: appRoutes.production.productNew,
      lazy: async () => ({
        Component: (await import('./pages/product-create-page')).ProductCreatePage,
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
      path: appRoutes.production.supplierCodes,
      lazy: async () => ({
        Component: (await import('./pages/supplier-code-list-page')).SupplierCodeListPage,
      }),
    },
    {
      //  Đường cũ của màn Duyệt (CR-817): chuyển về màn gộp, mở sẵn bộ lọc Chờ duyệt, để link trong thông báo hay ghi chú cũ không chết.
      path: appRoutes.production.supplierCodeApproval,
      element: <Navigate to={appRoutes.production.supplierCodesPending} replace />,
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
      path: appRoutes.production.productBrands,
      lazy: async () => ({
        Component: (await import('./pages/product-brand-list-page')).ProductBrandListPage,
      }),
    },
    {
      path: `${appRoutes.production.productBrands}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/product-brand-detail-page')).ProductBrandDetailPage,
      }),
    },
    {
      path: appRoutes.production.wasteSets,
      lazy: async () => ({
        Component: (await import('./pages/waste-set-list-page')).WasteSetListPage,
      }),
    },
    {
      path: `${appRoutes.production.wasteSets}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/waste-set-detail-page')).WasteSetDetailPage,
      }),
    },
    {
      path: appRoutes.production.attributes,
      lazy: async () => ({
        Component: (await import('./pages/attribute-list-page')).AttributeListPage,
      }),
    },
    {
      path: appRoutes.production.attributeTemplateNew,
      lazy: async () => ({
        Component: (await import('./pages/attribute-template-page')).AttributeTemplatePage,
      }),
    },
    {
      path: `${appRoutes.production.attributes}/templates/:id`,
      lazy: async () => ({
        Component: (await import('./pages/attribute-template-page')).AttributeTemplatePage,
      }),
    },
    {
      path: `${appRoutes.production.attributes}/:id`,
      lazy: async () => ({
        Component: (await import('./pages/attribute-detail-page')).AttributeDetailPage,
      }),
    },
    {
      path: appRoutes.production.contracts,
      lazy: async () => ({
        Component: (await import('./pages/contract-list-page')).ContractListPage,
      }),
    },
    {
      path: appRoutes.production.contractNew,
      lazy: async () => ({
        Component: (await import('./pages/contract-create-page')).ContractCreatePage,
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
