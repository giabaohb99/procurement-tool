import {
  Boxes,
  ClipboardList,
  Warehouse,
  CircleCheck,
  CircleX,
  Clock,
  Hash,
  History,
  ImageIcon,
  Package,
  Shapes,
  ShoppingCart,
  SlidersHorizontal,
  Tag,
} from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_KIND, ITEM_KIND_CODE, labelOf } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { BlockSectionHeader } from '@/shared/ui/block-section-header'
import { Card } from '@/shared/ui/card'
import { formatDateTime } from '@/shared/utils/format-date'
import { Label } from '@/shared/ui/label'
import { ProductAttributesTab } from '../components/product-attributes-tab'
import { ProductGroupsField } from '../components/product-groups-field'
import { ProductImagesField } from '../components/product-images-field'
import { ProductStatusField } from '../components/product-status-field'
import { ProductStatusHistory } from '../components/product-status-history'
import { ProductPackagingBlock } from '../components/product-packaging-block'
import { ProductFinishedBomBlock } from '../components/product-finished-bom-block'
import { ProductStockBlock } from '../components/product-stock-block'
import { RecordSidePanel } from '../components/record-side-panel'
import { ProductCodeField } from '../components/product-code-field'
import { PackagingExcelImportButton } from '@/modules/procurement/components/packaging-excel-import-button'
import { ProductPurchaseBlock } from '../components/product-purchase-block'
import type { Product } from '../types/product'
import { getProductStatusTone } from '../utils/status-tone'
import { VTBB_DATA_IMPORT } from './vtbb-data-import'

/** Nhóm mã hàng (Nguyên liệu, BTP, VTBB, HH, Chi phí) — số khớp `ItemKind` ở backend, nhãn từ bộ mã sinh. */
const ITEM_KIND_OPTIONS = ITEM_KIND.map((o) => ({ value: o.value, label: o.label }))

/** Nhóm mã có khối Định mức thành phẩm (gồm phần bao bì): hàng hóa thành phẩm, vật tư bao bì, và mã cũ chưa gắn loại (có thể là một trong hai). */
const PACKAGING_KINDS: (number | undefined)[] = [
  ITEM_KIND_CODE.PACKAGING,
  ITEM_KIND_CODE.FINISHED_GOOD,
  undefined,
  0,
]

/** Thuế suất GTGT hay dùng (phần trăm) — cùng bộ với ô VAT của dòng YCMH / ĐMH. */
const VAT_RATE_OPTIONS = [0, 5, 8, 10].map((rate) => ({ value: rate, label: `${rate}%` }))

export const PRODUCT_CRUD_CONFIG: CrudConfig<Product> = {
  entity: 'product',
  title: 'Sản phẩm & Vật tư',
  //  09/12/2026: người dùng muốn tiêu đề lớn đầu màn như ERP cũ, dù breadcrumb đã ghi cùng chữ.
  showListTitle: true,
  //  09/12/2026: hai nút như ERP cũ. Xuất Excel theo đúng bộ lọc đang áp; Nhân bản mở trang Thêm điền sẵn, mã gõ mới.
  exportExcel: { path: '/api/products/export/xlsx', filename: 'san-pham-vat-tu.xlsx' },
  //  Không chép giá cố định (mỗi lần đặt giá là một dòng lịch sử giá), ảnh, trạng thái và thuộc tính (khối riêng sau khi tạo).
  clone: { omitFields: ['code', 'fixed_purchase_price', 'status_id', 'is_active', 'product_status', 'product_images'] },
  unitLabel: 'sản phẩm',
  apiPath: '/api/products',
  storageKey: 'production.products',
  //  Tab "Lịch sử mua hàng" là một BẢNG — bóp còn 1024px là cụt cột.
  detailMaxWidth: 'max-w-none',
  listRoute: appRoutes.production.products,
  //  Sổ `/ui` C-02: nút "Thêm" mở TRANG riêng, không popup; bấm dòng vào trang chi tiết (mở là sửa được — UX-01).
  createRoute: appRoutes.production.productNew,
  detailRoute: (id) => appRoutes.production.productDetail(id),
  //  UX-02: Trao đổi + Lịch sử thao tác ở cột phải.
  //  08/12/2026: khối Lịch sử trạng thái nằm ở cột phải, ngay trên Lịch sử thao tác.
  sidePanel: (p) => (
    <RecordSidePanel
      entity="product"
      entityId={p.id}
      beforeHistory={
        <Card className="flex flex-col gap-4 p-5">
          <BlockSectionHeader
            icon={History}
            title="Lịch sử trạng thái"
            iconColor="text-amber-600 dark:text-amber-400"
          />
          <ProductStatusHistory productId={p.id} />
        </Card>
      }
    />
  ),
  renderToolbarExtra: () => <PackagingExcelImportButton kind={VTBB_DATA_IMPORT} />,
  searchParam: 'search',
  searchPlaceholder: 'Tìm theo mã, tên, mã HH…',
  quickFilters: [
    {
      //  QLSX đợt đầu: lọc theo nhóm của loại mã (máy chủ nhận `item_kind`).
      key: 'item_kind',
      label: 'Nhóm mã hàng',
      type: 'select',
      options: ITEM_KIND_OPTIONS,
    },
    {
      key: 'is_active',
      label: 'Trạng thái',
      type: 'select',
      options: [
        { value: 'true', label: 'Chọn được trên chứng từ' },
        { value: 'false', label: 'Tạm ngưng / Ngưng' },
      ],
    },
    {
      //  Kế hoạch 261207: người duyệt lọc nhanh các mã đang chờ duyệt đổi trạng thái.
      key: 'pending_status',
      label: 'Duyệt trạng thái',
      type: 'select',
      options: [{ value: 'true', label: 'Đang chờ duyệt' }],
    },
  ],
  getItemName: (p) => `${p.name} (${p.code})`,
  deleteWarning:
    'Mã sản phẩm này có thể đang nằm trong đơn mua hàng và phiếu khảo sát cũ. Xóa rồi thì các phiếu đó mất tên sản phẩm.',
  chips: (p) => [
    ...(p.code ? [{ icon: Hash, text: p.code, tone: 'code' as const }] : []),
    ...(p.code_type_code
      ? [
          {
            icon: Shapes,
            text: `Loại mã: ${p.code_type_code} · ${p.code_type_name} (${labelOf(ITEM_KIND, String(p.item_kind ?? ''))})`,
          },
        ]
      : []),
    ...(p.item_group ? [{ icon: Tag, text: `Phân loại: ${p.item_group}` }] : []),
    ...(p.unit ? [{ text: `ĐVT: ${p.unit}` }] : []),
    ...(p.hh_code ? [{ icon: Boxes, text: `Thành phẩm: ${p.hh_code}` }] : []),
    {
      //  Màu trạng thái thống nhất với Lịch sử trạng thái và danh sách (sổ `/ui` C-07).
      icon: p.is_active ? CircleCheck : CircleX,
      text: p.status_name || (p.is_active ? 'Đang hoạt động' : 'Ngưng sử dụng'),
      className: cn(
        'font-semibold',
        getProductStatusTone(p.status_code, p.status_allow_use ?? p.is_active),
      ),
    },
    ...(p.pending_status_change
      ? [{ icon: Clock, text: `Chờ duyệt: ${p.pending_status_change.to_status_name}` }]
      : []),
  ],
  columns: [
    {
      key: 'thumbnail_url',
      header: 'Ảnh',
      width: 60,
      cell: (p) =>
        p.thumbnail_url ? (
          <img src={p.thumbnail_url} alt="" className="size-8 rounded object-cover shadow-xs" />
        ) : (
          <div className="flex size-8 items-center justify-center rounded bg-muted/60 text-muted-foreground/60">
            <ImageIcon className="size-4" />
          </div>
        ),
    },
    {
      key: 'code',
      header: 'Mã sản phẩm',
      width: 140,
      sortable: true,
      hideable: false,
      cell: (p) => <span className="font-semibold text-primary">{p.code}</span>,
    },
    {
      key: 'name',
      header: 'Tên sản phẩm',
      width: 280,
      sortable: true,
      wrap: true,
      hideable: false,
      cell: (p) => <span className="font-medium">{p.name}</span>,
    },
    {
      //  Không bật xếp: Nhóm VTHH nằm ở bảng nối, một mã nhiều nhóm (luật §8 — không xếp được thì không cho bấm).
      key: 'groups',
      header: 'Nhóm VTHH',
      width: 180,
      wrap: true,
      cell: (p) => (p.groups?.length ? p.groups.map((g) => g.name).join(', ') : ''),
    },
    {
      //  Không bật xếp: máy chủ chưa nhận khóa xếp theo loại mã (luật §8 — cột không xếp được thì đừng cho bấm).
      key: 'code_type_code',
      header: 'Loại mã',
      width: 170,
      cell: (p) =>
        p.code_type_code ? (
          <span title={p.code_type_name}>
            <span className="font-medium">{p.code_type_code}</span>
            <span className="text-muted-foreground"> · {p.code_type_name}</span>
          </span>
        ) : (
          <span className="text-muted-foreground">Chưa gắn</span>
        ),
    },
    {
      key: 'item_group',
      header: 'Phân loại',
      width: 150,
      sortable: true,
      cell: (p) => p.item_group || '—',
    },
    {
      key: 'unit',
      header: 'ĐVT',
      width: 90,
      sortable: true,
      cell: (p) => p.unit || '—',
    },
    {
      key: 'hh_code',
      header: 'Mã HH',
      width: 120,
      sortable: true,
      cell: (p) => p.hh_code || '—',
    },
    {
      key: 'hh_name',
      header: 'Tên SP (HH)',
      width: 220,
      wrap: true,
      cell: (p) => <span className="text-muted-foreground">{p.hh_name || '—'}</span>,
    },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 130,
      sortable: true,
      cell: (p) => (
        <span className="flex flex-wrap items-center gap-1">
          <Badge
            variant="outline"
            className={cn(
              'font-semibold',
              getProductStatusTone(p.status_code, p.status_allow_use ?? p.is_active),
            )}
          >
            {p.status_name || (p.is_active ? 'Đang hoạt động' : 'Ngưng sử dụng')}
          </Badge>
          {p.pending_status_change && (
            <Badge
              variant="outline"
              className="border-amber-300 text-amber-700 dark:text-amber-400"
            >
              Chờ duyệt
            </Badge>
          )}
        </span>
      ),
    },
    {
      // bao-CR-300 (ticket 21) — cột "Ngày cập nhật", bấm lần đầu ra mới nhất trước.
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (p) => formatDateTime(p.updated_at) || '',
    },
  ],
  filterConfig: {
    fields: [
      { name: 'code', label: 'Mã sản phẩm', type: 'text' },
      { name: 'name', label: 'Tên sản phẩm', type: 'text' },
      { name: 'item_group', label: 'Phân loại', type: 'text' },
      { name: 'unit', label: 'ĐVT', type: 'text' },
      { name: 'hh_code', label: 'Mã HH (sản phẩm)', type: 'text' },
      { name: 'hh_name', label: 'Tên SP (HH)', type: 'text' },
      {
        name: 'is_active',
        label: 'Trạng thái',
        type: 'select',
        options: [
          { value: 'true', label: 'Đang dùng' },
          { value: 'false', label: 'Ngừng / Ẩn' },
        ],
      },
    ],
  },
  formFields: [
    //  Kế hoạch 261207: khối Thông tin sản phẩm theo mẫu MISA AMIS (danh mục vật tư hàng hóa), xếp từng cặp hai cột đúng
    //  thứ tự người dùng chốt ngày 08/12/2026: Loại mã | Mã sản phẩm, Tên sản phẩm | Tên pháp lý, Nhóm VTHH | Trạng thái.
    //  Ô trạng thái không đi theo nút Lưu: chọn trạng thái khác là bật hộp xác nhận ghi lý do (có thể cần duyệt).
    {
      //  QLSX đợt đầu: loại mã quyết định mẫu mã và bộ thuộc tính (khối Thuộc tính). Mã cũ gắn loại sau thì mã phải
      //  mang đúng tiền tố của loại — máy chủ chặn.
      name: 'code_type_id',
      label: 'Loại mã',
      type: 'select',
      searchable: true,
      source: { url: '/api/item-code-types', valueKey: 'id', labelKey: 'display_name' },
      placeholder: 'Chọn loại mã (tiền tố)',
      hint: 'Ví dụ HH · Hàng hóa thành phẩm, CPT · Chai PET tròn. Bỏ trống với mã cũ không theo quy tắc.',
    },
    {
      name: 'code',
      label: 'Mã sản phẩm',
      type: 'custom',
      fullWidth: false,
      required: true,
      //  Không `readonlyOnEdit`: lúc sửa, ô tự khóa trừ khi máy chủ báo `code_edit.allowed` (Quản trị, mã chưa dùng).
      render: ({ control, name, disabled }) => (
        <ProductCodeField control={control} name={name} disabled={disabled} />
      ),
    },
    {
      name: 'name',
      label: 'Tên sản phẩm',
      type: 'text',
      required: true,
      placeholder: 'VD: ICARE - Anti Coro nCoV - Nano Ag+ - 100ml',
    },
    {
      name: 'legal_name',
      label: 'Tên pháp lý',
      type: 'text',
      placeholder: 'Tên pháp lý theo hồ sơ công bố…',
    },
    {
      name: 'group_ids',
      label: 'Nhóm VTHH',
      type: 'custom',
      fullWidth: false,
      render: ({ control, name, disabled }) => (
        <div className="space-y-1.5">
          <Label>Nhóm VTHH</Label>
          <ProductGroupsField control={control} name={name} disabled={disabled} />
        </div>
      ),
    },
    {
      name: 'product_status',
      label: 'Trạng thái hoạt động',
      type: 'custom',
      fullWidth: false,
      render: () => <ProductStatusField />,
    },
    {
      name: 'unit',
      label: 'Đơn vị tính',
      type: 'select',
      searchable: true,
      source: { url: '/api/units', valueKey: 'name', labelKey: 'name' },
      placeholder: 'Chọn ĐVT',
      hint: 'Đơn vị nhập kho, tính tồn. Nên chọn đơn vị nhỏ nhất.',
    },
    {
      name: 'production_unit',
      label: 'Đơn vị tính sản xuất',
      type: 'select',
      searchable: true,
      source: { url: '/api/units', valueKey: 'name', labelKey: 'name' },
      placeholder: 'Chọn ĐVT sản xuất',
      hint: 'Đơn vị dùng trên lệnh sản xuất và định mức, nếu khác ĐVT.',
    },
    {
      name: 'min_stock',
      step: 'any',
      label: 'Tồn tối thiểu',
      type: 'number',
      nullWhenEmpty: true,
      defaultValue: '', // trống = chưa khai, không phải 0
      placeholder: 'Theo ĐVT',
    },
    {
      name: 'max_stock',
      step: 'any',
      label: 'Tồn tối đa',
      type: 'number',
      nullWhenEmpty: true,
      defaultValue: '', // trống = chưa khai, không phải 0
      placeholder: 'Theo ĐVT',
    },
    {
      name: 'fixed_purchase_price',
      step: 'any',
      label: 'Đơn giá mua cố định',
      type: 'number',
      nullWhenEmpty: true,
      defaultValue: '', // trống = chưa khai, không phải 0
      placeholder: 'VND / ĐVT',
      hint: 'Giá quy định để tạm tính khi chưa có báo giá. Mỗi lần đổi giá được lưu lại thành lịch sử.',
    },
    {
      name: 'loss_rate',
      step: 'any',
      label: 'Tỷ lệ hao hụt (%)',
      type: 'number',
      nullWhenEmpty: true,
      defaultValue: '', // trống = chưa khai, không phải 0
      placeholder: 'VD: 2.5',
    },
    {
      name: 'vat_rate',
      label: 'Thuế suất GTGT (%)',
      type: 'select',
      options: VAT_RATE_OPTIONS,
      placeholder: 'Chọn thuế suất',
    },
    {
      name: 'product_images',
      label: 'Ảnh sản phẩm',
      type: 'custom',
      render: () => <ProductImagesField />,
    },
    {
      name: 'description',
      label: 'Mô tả, ghi chú',
      type: 'textarea',
      fullWidth: true,
      placeholder: 'Công dụng, đặc điểm, quy cách đóng gói…',
    },
    //  Các ô cũ của Thu mua vẫn được dùng (tên hóa đơn, phân loại bao bì, liên kết mã HH, thông số tự điền vào ĐMH).
    {
      name: 'invoice_name',
      label: 'Tên trên hóa đơn',
      type: 'text',
      section: 'Mua hàng & liên kết',
      placeholder: 'Tên xuất trên hóa đơn GTGT…',
    },
    {
      name: 'item_group',
      label: 'Phân loại',
      type: 'select',
      section: 'Mua hàng & liên kết',
      searchable: true,
      source: { url: '/api/item-groups', valueKey: 'name', labelKey: 'name' },
      placeholder: 'Chọn phân loại',
      hint: 'Phân loại của Thu mua (Chai PET, Nhãn decal…), kèm số ngày mua quy định.',
    },
    {
      name: 'hh_code',
      label: 'Mã HH (thành phẩm) liên kết',
      type: 'text',
      section: 'Mua hàng & liên kết',
      placeholder: 'VD: HH2573',
      hint: 'Với vật tư bao bì: mã hàng hóa thành phẩm dùng vật tư này. Mã HH để trống.',
    },
    {
      name: 'hh_name',
      label: 'Tên sản phẩm (HH) liên kết',
      type: 'text',
      section: 'Mua hàng & liên kết',
      placeholder: 'Tên thành phẩm / hàng hóa tương ứng…',
    },
    {
      name: 'specs',
      label: 'Thông số kỹ thuật',
      type: 'textarea',
      section: 'Mua hàng & liên kết',
      fullWidth: true,
      placeholder: 'Kích thước, độ dày, chất liệu, xuất xứ…',
      hint: 'Tự động điền vào ô "Xuất xứ / TSKT / chất liệu" của dòng hàng khi chọn sản phẩm này trong Đơn mua hàng.',
    },
  ],
  //  07/12/2026: trang chi tiết bày theo KHỐI như trang Duyệt dấu — không dải tab, mỗi phần một thẻ có tiêu đề icon.
  detailLayout: 'blocks',
  infoBlock: {
    title: 'Thông tin sản phẩm',
    icon: Package,
    iconColor: 'text-blue-600 dark:text-blue-400',
  },
  tabs: [
    {
      key: 'attributes',
      label: 'Thuộc tính',
      icon: SlidersHorizontal,
      iconColor: 'text-violet-600 dark:text-violet-400',
      render: (product) => <ProductAttributesTab productId={product.id} />,
    },
    //  08/12/2026: đối chiếu bảng "Thông tin có trên trang Sản phẩm" (bộ câu hỏi vòng 2) — nhóm Bao bì và nhãn, Định mức
    //  (thành phần bao bì không kèm giá, ai xem được sản phẩm đều xem được) và Tồn kho (gác `inventory.read`, lọc theo pháp nhân).
    //  BĐM thành phẩm (08/12/2026): BTP + mọi vật tư kể cả thùng con / hộp, có bên cấp và duyệt — nguồn vật tư của lệnh gia công.
    //  12/12/2026: gộp khối Bao bì và định mức vào đây. Vật tư bao bì / mã chưa gắn loại không có BĐM riêng thì thấy các thành
    //  phẩm đang dùng mã này.
    {
      key: 'finished-bom',
      label: 'Định mức thành phẩm',
      icon: ClipboardList,
      iconColor: 'text-violet-600 dark:text-violet-400',
      visible: (product) => PACKAGING_KINDS.includes(product.item_kind),
      render: (product) =>
        product.item_kind === ITEM_KIND_CODE.FINISHED_GOOD ? (
          <ProductFinishedBomBlock product={product} />
        ) : (
          <ProductPackagingBlock productId={product.id} />
        ),
    },
    {
      key: 'stock',
      label: 'Tồn kho',
      icon: Warehouse,
      iconColor: 'text-sky-600 dark:text-sky-400',
      permission: { entity: 'inventory', action: 'read' },
      visible: (product) => product.item_kind !== ITEM_KIND_CODE.COST,
      render: (product) => <ProductStockBlock productId={product.id} />,
    },
    {
      key: 'purchase-history',
      label: 'Lịch sử mua hàng',
      icon: ShoppingCart,
      iconColor: 'text-emerald-600 dark:text-emerald-400',
      render: (product) => <ProductPurchaseBlock product={product} />,
    },
  ],
}
