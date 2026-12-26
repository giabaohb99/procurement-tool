import { appRoutes } from '@/shared/constants/app-routes'
import { PLAIN_CODE_RULE, type CrudConfig } from '@/shared/crud'
import { ActiveStateBadge } from '../components/active-state-badge'
import { ActiveSwitchField } from '../components/active-switch-field'
import { ProductBrandCompanyField } from '../components/product-brand-company-field'
import { ProductBrandDetailHero } from '../components/product-brand-detail-hero'
import { ProductBrandDetailRelated } from '../components/product-brand-detail-related'
import { ProductBrandListCard } from '../components/product-brand-list-card'
import { ProductBrandOrderDeptField } from '../components/product-brand-order-dept-field'
import type { ProductBrand } from '../types/product-brand'

const ACTIVE_OPTIONS = [
  { value: 'true', label: 'Đang dùng' },
  { value: 'false', label: 'Ngừng / Ẩn' },
]

/**
 * Danh mục Thương hiệu hàng hóa (duoc-CR-915): nhãn hàng in trên sản phẩm (DEGO, ABA, IDA…), KHÁC danh mục Bộ phận đặt hàng của Thu mua.
 * Dùng chung khóa quyền `product`, máy chủ không mở nhập / xuất CSV.
 */
export const PRODUCT_BRAND_CRUD_CONFIG: CrudConfig<ProductBrand> = {
  entity: 'product',
  title: 'Thương hiệu hàng hóa',
  unitLabel: 'thương hiệu',
  apiPath: '/api/product-brands',
  storageKey: 'production.product-brands',
  listRoute: appRoutes.production.productBrands,
  detailRoute: (id) => appRoutes.production.productBrandDetail(id),
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên thương hiệu…',
  quickFilters: [{ key: 'is_active', label: 'Trạng thái', type: 'select', mobilePinned: true, options: ACTIVE_OPTIONS }],
  getItemName: (b) => `${b.name || b.code} (${b.code})`,
  deleteWarning: 'Thương hiệu đang gắn ở sản phẩm, phiếu kho hoặc hồ sơ pháp lý thì không xóa được, chỉ ngừng dùng.',
  detailMaxWidth: 'max-w-none',
  extraBeside: true,
  hideIdentityCard: true,
  hideActivity: true,
  renderFormHeader: (b) => <ProductBrandDetailHero brand={b} />,
  renderExtra: (b) => <ProductBrandDetailRelated brand={b} />,
  mobileCard: (b) => <ProductBrandListCard brand={b} />,
  mobileSort: true,
  mobileToolbar: true,
  mobileStickyFooter: true,
  columns: [
    {
      key: 'code',
      header: 'Mã thương hiệu',
      width: 160,
      sortable: true,
      hideable: false,
      cell: (b) => <span className="font-semibold text-primary">{b.code}</span>,
    },
    {
      key: 'name',
      header: 'Tên thương hiệu',
      width: 260,
      sortable: true,
      hideable: false,
      cell: (b) => <span className="font-medium">{b.name || '—'}</span>,
    },
    {
      key: 'order_dept_code',
      header: 'Mã bộ phận đặt hàng',
      width: 190,
      sortable: true,
      cell: (b) => b.order_dept_code || <span className="text-muted-foreground/60">—</span>,
    },
    {
      //  Không cho xếp: ô hiện TÊN công ty, máy chủ chỉ xếp được theo id (luật xếp cột mục 8).
      key: 'default_company_id',
      header: 'Công ty mặc định',
      width: 260,
      wrap: true,
      cell: (b) => b.default_company_name || <span className="text-muted-foreground/60">—</span>,
    },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 140,
      sortable: true,
      cell: (b) => <ActiveStateBadge active={b.is_active} />,
    },
  ],
  filterConfig: {
    fields: [
      { name: 'code', label: 'Mã thương hiệu', type: 'text' },
      { name: 'name', label: 'Tên thương hiệu', type: 'text' },
      { name: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
  },
  formFields: [
    {
      name: 'code',
      label: 'Mã thương hiệu',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      hiddenOnEdit: true,
      placeholder: 'VD: DEGO, ABA, IDA',
      pattern: PLAIN_CODE_RULE,
      hint: 'Chữ không dấu và số, viết liền. Không sửa được sau khi tạo.',
    },
    {
      name: 'name',
      label: 'Tên thương hiệu',
      type: 'text',
      required: true,
      placeholder: 'VD: DEGO AGROCHEM',
      hint: 'Nhãn hàng của sản phẩm, hiện ở ô chọn Thương hiệu.',
    },
    {
      name: 'order_dept_code',
      label: 'Bộ phận đặt hàng',
      type: 'custom',
      fitColumn: true,
      defaultValue: '',
      render: (ctx) => <ProductBrandOrderDeptField {...ctx} />,
    },
    {
      name: 'default_company_id',
      label: 'Công ty mặc định',
      type: 'custom',
      fitColumn: true,
      defaultValue: null,
      render: (ctx) => <ProductBrandCompanyField {...ctx} />,
    },
    {
      name: 'is_active',
      label: 'Trạng thái hoạt động',
      type: 'custom',
      defaultValue: true,
      render: (ctx) => <ActiveSwitchField {...ctx} hint="Tắt thì đánh dấu ngừng dùng, sản phẩm và phiếu cũ giữ nguyên." />,
    },
  ],
}
