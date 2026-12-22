import { ProductThumbnail } from '../components/product-thumbnail'
import { Boxes, CalendarClock, CircleCheck, CircleX, Hash, Tag } from 'lucide-react'

import { Link } from 'react-router-dom'
import { ProductImages } from '../components/product-images'
import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_ROLE, PRODUCT_BIZ_STATUS, PRODUCT_DESIGN_STATUS, PRODUCT_LEGAL_STATUS } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDateTime } from '@/shared/utils/format-date'
import { ProductExportButton } from '../components/product-export-button'
import { PRODUCT_LIST_EXTRA_COLUMNS } from './product-list-extra-columns'
import { ProductListCard } from '../components/product-list-card'
import { ProductStockTab } from '../components/product-stock-tab'
import { PurchaseHistoryTable } from '../components/purchase-history-table'
import { PRODUCT_P4_P6_TABS } from './product-detail-tabs'
import type { Product } from '../types/product'
import { isStockTracked } from '../utils/product-stock'
import { ProductCodeField } from '../components/product-code-field'
import { ProductStockChips } from '../components/product-stock-chips'
import { ProductItemGroupField } from '../components/product-item-group-field'
import { ITEM_GROUP_LABEL } from '../utils/item-group-options'
import { ALL_ITEM_ROLES, FINISHED_ITEM_ROLE, ITEM_ROLE_FORM_OPTIONS, ITEM_ROLE_HINT } from '../utils/item-roles'

export const PRODUCT_CRUD_CONFIG: CrudConfig<Product> = {
  entity: 'product',
  title: 'Sản phẩm & Vật tư',
  unitLabel: 'sản phẩm',
  apiPath: '/api/products',
  storageKey: 'production.products',
  //  Tab "Lịch sử mua hàng" là một BẢNG — bóp còn 1024px là cụt cột.
  detailMaxWidth: 'max-w-none',
  //  duoc-CR-831: hộp Thêm / Sửa rộng cho hai cột thoáng; hộp vẫn co theo màn hẹp (`max-w-[calc(100%-2rem)]` của DialogContent).
  dialogMaxWidth: 'sm:max-w-3xl',
  createRoute: appRoutes.production.productNew,
  listRoute: appRoutes.production.products,
  detailRoute: (id) => appRoutes.production.productDetail(id),
  //  Máy chủ không nhận `item_role` thì chỉ trả loại 0, 1, 2 (giấu 5.390 thành phẩm). Khóa TRẦN nên bộ lọc nâng cao *hoặc* không nối OR vào.
  //  `include=bom,legal` (duoc-CR-824, đợt 3b) đòi máy chủ trả thêm cờ có-định-mức và tình trạng pháp lý TÍNH cho cả trang bằng
  //  hai truy vấn gộp; thiếu `legal_name.read` thì trường pháp lý là null (không lỗi). Chỉ màn Sản xuất gửi nên Thu mua không đổi.
  fixedListParams: { item_role: ALL_ITEM_ROLES, include: 'bom,legal' },
  //  duoc-CR-824 (đợt 3b): trang chi tiết đã có tab *Lịch sử thay đổi*, khối *Hoạt động* ở tab Thông tin chỉ lặp lại.
  hideActivity: true,
  renderToolbarExtra: (ctx) => <ProductExportButton ctx={ctx} />,
  renderMobileToolbarExtra: (ctx) => <ProductExportButton ctx={ctx} compact />,
  searchParam: 'search',
  searchPlaceholder: 'Tìm theo mã, tên, mã HH…',
  //  duoc-CR-823: danh sách ít đổi, nhiều người mở; ghi xong vẫn làm mới ngay (invalidate bỏ qua staleTime).
  listStaleTime: 60 * 1000,
  //  Ba ô lọc nhanh GỌI THẬT tham số của `GET /api/products` (backend mở ở duoc-CR-823): so khớp chính xác theo mã / id,
  //  không còn LIKE chữ ("Nhóm 3" không kéo "Nhóm 30"). Giá trị 'all' là "bỏ lọc", id thật không bao giờ là chuỗi 'all'.
  quickFilters: [
    //  Chọn *Tất cả* là xóa tham số: danh sách rơi về giá trị cố định (đủ sáu loại), không về mặc định của máy chủ.
    { key: 'item_role', label: 'Loại mã', type: 'select', options: ITEM_ROLE.map(({ value, label }) => ({ value, label })) },
    {
      key: 'biz_status',
      label: 'Trạng thái',
      type: 'select',
      options: PRODUCT_BIZ_STATUS.map(({ value, label }) => ({ value, label })),
    },
    //  duoc-CR-824 (đợt 3b): lọc ở máy chủ bằng `has_active_bom=true|false` (EXISTS trên bản hiệu lực); chọn Tất cả là bỏ tham số.
    {
      key: 'has_active_bom',
      label: 'Định mức',
      type: 'select',
      options: [
        { value: 'true', label: 'Đã có định mức' },
        { value: 'false', label: 'Chưa có định mức' },
      ],
    },
    { key: 'brand_id', label: 'Thương hiệu', type: 'select', sourceUrl: '/api/product-brands' },
    //  Danh mục KHÁC của khóa quyền `product`: người thiếu `item_group.read` sẽ ăn 403, nên ẩn ô thay vì dựng ô hỏng.
    {
      key: 'item_group_id',
      label: ITEM_GROUP_LABEL,
      type: 'select',
      sourceUrl: '/api/item-groups',
      permission: { entity: 'item_group', action: 'read' },
    },
  ],
  //  duoc-CR-833: khổ điện thoại hiện THẺ thay bảng 10 cột; bấm thẻ mở trang chi tiết như bấm dòng, ô "Xếp theo" thay tiêu đề cột.
  mobileCard: (p) => <ProductListCard product={p} />,
  mobileSort: true,
  mobileToolbar: true,
  mobileStickyFooter: true,
  getItemName: (p) => `${p.name} (${p.code})`,
  deleteWarning:
    'Mã sản phẩm này có thể đang nằm trong đơn mua hàng và phiếu khảo sát cũ. Xóa rồi thì các phiếu đó mất tên sản phẩm.',
  chips: (p) => [
    ...(p.code ? [{ icon: Hash, text: p.code, tone: 'code' as const }] : []),
    //  bao-CR-810 (L5): nhãn Loại mã ở đầu trang để thấy ngay mã đã đúng loại chưa.
    ...(p.item_role_label ? [{ text: `Loại mã: ${p.item_role_label}` }] : []),
    ...(p.item_group ? [{ icon: Tag, text: `${ITEM_GROUP_LABEL}: ${p.item_group}` }] : []),
    ...(p.unit ? [{ text: `ĐVT: ${p.unit}` }] : []),
    //  duoc-CR-854: số ngày hạn dùng (anh Bảo thêm ô ở cụm lô) để thấy ngay hàng có hạn hay không, khỏi mở phần Thông tin.
    ...(p.shelf_life_days ? [{ icon: CalendarClock, text: `Hạn dùng: ${p.shelf_life_days.toLocaleString("vi-VN")} ngày` }] : []),
    //  bao-CR-810 (N1): *Thành phẩm: X* làm tưởng chính mã này là thành phẩm; hai ô HH chỉ ghi vật tư dùng cho thành phẩm nào.
    ...(p.hh_code ? [{ icon: Boxes, text: `Dùng cho: ${p.hh_code}` }] : []),
    {
      icon: p.is_active ? CircleCheck : CircleX,
      text: p.is_active ? 'Đang dùng' : 'Ngừng / Ẩn',
      tone: p.is_active ? ('ok' as const) : ('muted' as const),
    },
  ],
  //  duoc-CR-854: chip tồn dùng được và lô sắp / đã hết hạn, đọc từ Kho (tự nạp nên không nằm trong `chips` tĩnh).
  chipsSuffix: (p) => <ProductStockChips productId={p.id} tracksStock={isStockTracked(p)} />,
  columns: [
    {
      key: 'thumbnail_url',
      header: 'Ảnh',
      width: 60,
      cell: (p) => (
        <Link
          to={appRoutes.production.productDetail(p.id)}
          onClick={(event) => event.stopPropagation()}
          aria-label={`Ảnh sản phẩm ${p.code}`}
          title="Ảnh sản phẩm"
          className="inline-flex rounded hover:ring-2 hover:ring-primary"
        >
          <ProductThumbnail product={p} className="size-8" />
        </Link>
      ),
    },
    {
      key: 'code',
      header: 'Mã hàng',
      width: 140,
      sortable: true,
      hideable: false,
      cell: (p) => <span className="font-semibold text-primary">{p.code}</span>,
    },
    {
      key: 'name',
      header: 'Tên hàng',
      width: 280,
      sortable: true,
      wrap: true,
      hideable: false,
      cell: (p) => <span className="font-medium">{p.name}</span>,
    },
    {
      key: 'item_role',
      header: 'Loại mã',
      width: 130,
      sortable: true,
      cell: (p) => p.item_role_label || '—',
    },
    {
      key: 'item_group',
      header: ITEM_GROUP_LABEL,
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
    ...PRODUCT_LIST_EXTRA_COLUMNS,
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
        <Badge variant={p.is_active ? 'default' : 'secondary'}>
          {p.is_active ? 'Đang dùng' : 'Ngừng'}
        </Badge>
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
      { name: 'code', label: 'Mã hàng', type: 'text' },
      { name: 'name', label: 'Tên hàng', type: 'text' },
      { name: 'item_group', label: ITEM_GROUP_LABEL, type: 'text' },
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
      //  duoc-CR-823: hai cột mã trạng thái, lọc chính xác ở máy chủ (`design_status__eq`, `legal_status__eq`...).
      {
        name: 'design_status',
        label: 'Trạng thái thiết kế',
        type: 'select',
        options: PRODUCT_DESIGN_STATUS.map(({ value, label }) => ({ value, label })),
      },
      {
        //  duoc-CR-829: ô TAY của người phụ trách, không phải kết quả máy tính từ giấy tờ (xem tab Pháp lý của mã).
        name: 'legal_status',
        label: 'Trạng thái pháp lý (người phụ trách đặt)',
        type: 'select',
        options: PRODUCT_LEGAL_STATUS.map(({ value, label }) => ({ value, label })),
      },
    ],
  },
  //  bao-CR-810 (biên bản 21/12/2026): ô Loại mã bắt buộc đứng đầu; ô Mã hàng và Phân loại hàng là ô tự vẽ (chuẩn hóa mã, báo trùng,
  //  gợi ý mã kế tiếp, lọc phân loại theo loại mã). Trang Thêm thay lựa chọn Loại mã bằng bản bỏ *Chưa phân loại*
  //  (`pages/product-create-page.tsx`); trang chi tiết giữ đủ sáu loại để mã cũ chưa phân loại vẫn lưu được.
  formFields: [
    {
      name: 'item_role',
      label: 'Loại mã',
      type: 'select',
      required: true,
      options: ITEM_ROLE_FORM_OPTIONS,
      placeholder: 'Chọn loại mã',
      hint: ITEM_ROLE_HINT,
    },
    {
      name: 'item_group',
      label: ITEM_GROUP_LABEL,
      type: 'custom',
      fitColumn: true,
      defaultValue: '',
      render: ({ control, name, disabled }) => (
        <ProductItemGroupField control={control} name={name} disabled={disabled} />
      ),
    },
    {
      name: 'code',
      label: 'Mã hàng',
      type: 'custom',
      required: true,
      readonlyOnEdit: true,
      fitColumn: true,
      defaultValue: '',
      render: ({ control, name, disabled }) => (
        <ProductCodeField control={control} name={name} disabled={disabled} />
      ),
    },
    {
      name: 'name',
      label: 'Tên hàng',
      type: 'text',
      required: true,
      placeholder: 'VD: Nhãn chai 500ml…',
      hint: 'Tên hiển thị nội bộ của mã: vật tư, bao bì, nguyên liệu hay thành phẩm.',
    },
    {
      name: 'invoice_name',
      label: 'Tên trên hóa đơn',
      type: 'text',
      placeholder: 'Tên xuất trên hóa đơn GTGT…',
      hint: 'Tên hàng hóa đầy đủ in trên hóa đơn tài chính.',
    },
    {
      name: 'legal_name',
      label: 'Tên pháp lý',
      type: 'text',
      placeholder: 'Tên pháp lý theo hồ sơ công bố…',
      //  Mã đã gắn tên pháp lý thì máy chủ chép lại chữ theo id (duoc-CR-824): ô chữ này gõ vào cũng bị ghi đè nên ẩn.
      showWhen: (v) => !v.legal_name_id,
      hint: 'Mã đã gắn tên pháp lý thì đổi ở tab Pháp lý.',
    },
    {
      name: 'unit',
      label: 'Đơn vị tính',
      type: 'select',
      source: { url: '/api/units', valueKey: 'name', labelKey: 'name' },
      placeholder: 'Chọn ĐVT',
      searchable: true,
    },
    //  bao-CR-810 cụm D lô: máy chủ có sẵn `shelf_life_days` (0..36500, null = không tự tính hạn; duoc-CR-809). Ô trống gửi
    //  `null` để xóa giá trị; không có `nullWhenEmpty` thì ô trống thành 0 (vẫn là "không tính" nhưng mất phân biệt chưa nhập).
    {
      name: 'shelf_life_days',
      label: 'Số ngày hạn dùng',
      type: 'number',
      nullWhenEmpty: true,
      defaultValue: '',
      placeholder: 'VD: 730',
      hint: 'Để trống nếu hàng không có hạn. Khi ghi lần nhận, máy tự tính hạn dùng = ngày sản xuất + số ngày này.',
    },
    //  bao-CR-810 (N1): hai ô ghi vật tư này DÙNG CHO thành phẩm nào, không phải chỗ tạo mã thành phẩm. Vô nghĩa với chính thành
    //  phẩm nên ẩn khi Loại mã là Thành phẩm (giá trị cũ vẫn gửi lên nguyên, chỉ là ẩn hiển thị).
    {
      name: 'hh_code',
      label: 'Dùng cho thành phẩm (mã)',
      type: 'text',
      placeholder: 'VD: TP-01…',
      showWhen: (v) => String(v.item_role ?? '') !== FINISHED_ITEM_ROLE,
      hint: 'Không bắt buộc. Vật tư này dùng cho thành phẩm nào; gõ tay, không tự nối với mã thành phẩm.',
    },
    {
      name: 'hh_name',
      label: 'Dùng cho thành phẩm (tên)',
      type: 'text',
      placeholder: 'Tên thành phẩm…',
      showWhen: (v) => String(v.item_role ?? '') !== FINISHED_ITEM_ROLE,
      hint: 'Không bắt buộc. Hai ô Dùng cho thành phẩm đi theo dòng hàng khi chọn mã này trong Đơn mua hàng.',
    },
    {
      name: 'specs',
      label: 'Thông số kỹ thuật',
      type: 'textarea',
      fullWidth: true,
      placeholder: 'Kích thước, độ dày, chất liệu, xuất xứ…',
      hint: 'Tự động điền vào ô "Xuất xứ / TSKT / chất liệu" của dòng hàng khi chọn sản phẩm này trong Đơn mua hàng.',
    },
    {
      name: 'is_active',
      label: 'Trạng thái hoạt động',
      type: 'switch',
      fullWidth: true,
      defaultValue: true,
      hint: 'Ngừng dùng sẽ ẩn khỏi ô chọn sản phẩm khi tạo đơn; dữ liệu cũ vẫn giữ nguyên.',
    },
  ],
  //  Ô chọn giữ chuỗi ('1'); máy chủ nhận số nên đổi lại trước khi gửi.
  buildPayload: (payload) =>
    payload.item_role === '' || payload.item_role === undefined || payload.item_role === null
      ? payload
      : { ...payload, item_role: Number(payload.item_role) },
  renderFormHeader: (product) => <ProductImages key={product.id} productId={product.id} />,
  tabs: [
    {
      key: 'purchase-history',
      label: 'Lịch sử mua hàng',
      render: (product) => <PurchaseHistoryTable productCode={product.code} />,
    },
    {
      //  Tồn kho hiện có, đọc từ API Kho sản xuất (duoc-CR-813, 12/12/2026) — không lưu trên sản phẩm.
      key: 'stock',
      label: 'Tồn kho',
      //  Thiếu quyền xem tồn kho thì KHÔNG hiện tab (anh Được 12/12/2026), không để người ta mở ra rồi ăn câu "chưa được cấp quyền".
      permission: { entity: 'stock', action: 'read' },
      render: (product) => <ProductStockTab productId={product.id} productCode={product.code} />,
    },
    ...PRODUCT_P4_P6_TABS,
  ],
}
