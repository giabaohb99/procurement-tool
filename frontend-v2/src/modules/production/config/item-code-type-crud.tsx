import { CircleCheck, CircleX, Hash, Package, Shapes } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { ITEM_CODE_RULE, ITEM_KIND, labelOf } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { CodeTypeAttributesEditor } from '../components/code-type-attributes-editor'
import { RecordSidePanel } from '../components/record-side-panel'
import type { ItemCodeType } from '../types/item-master'

const kindOptions = ITEM_KIND.map((o) => ({ value: Number(o.value), label: o.label }))
const ruleOptions = ITEM_CODE_RULE.map((o) => ({ value: Number(o.value), label: o.label }))

/**
 * Danh mục LOẠI MÃ (QLSX đợt đầu, CN-SX-01): mỗi dòng một tiền tố mã của phòng Sản xuất (CPT = chai PET tròn, NHG = nhãn
 * giấy, NAP = nắp...). Loại mã quyết định mẫu mã, cách gợi ý mã và bộ thuộc tính trên form mã hàng. Mượn quyền
 * `item_group` (Phân loại VTBB/NL) cho tới khi phòng Sản xuất chốt ai giữ danh mục.
 */
export const ITEM_CODE_TYPE_CRUD_CONFIG: CrudConfig<ItemCodeType> = {
  entity: 'item_group',
  auditEntity: 'item_code_type',
  title: 'Loại mã',
  description: 'Tiền tố mã theo quy tắc khai báo sản xuất: quyết định mẫu mã, cách gợi ý mã và bộ thuộc tính của mã hàng.',
  unitLabel: 'loại mã',
  apiPath: '/api/item-code-types',
  storageKey: 'production.item-code-types',
  detailMaxWidth: 'max-w-none',
  listRoute: appRoutes.production.itemCodeTypes,
  createRoute: appRoutes.production.itemCodeTypeNew,   // sổ `/ui` C-02: thêm mới là trang riêng
  detailRoute: (id) => appRoutes.production.itemCodeTypeDetail(id),
  sidePanel: (t) => <RecordSidePanel entity="item_code_type" entityId={t.id} />,   // UX-02
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên loại mã…',
  defaultSort: { by: 'sort_order', dir: 'asc' },
  quickFilters: [
    { key: 'item_kind', label: 'Nhóm', type: 'select', options: ITEM_KIND.map((o) => ({ value: o.value, label: o.label })) },
    {
      key: 'is_active',
      label: 'Trạng thái',
      type: 'select',
      options: [
        { value: 'true', label: 'Đang dùng' },
        { value: 'false', label: 'Ngừng dùng' },
      ],
    },
  ],
  getItemName: (t) => `${t.code} · ${t.name}`,
  deleteWarning: 'Chỉ xóa được loại mã chưa gắn mã hàng nào; loại đã dùng thì chuyển sang ngừng dùng.',
  chips: (t) => [
    { icon: Hash, text: t.code, tone: 'code' as const },
    { icon: Shapes, text: labelOf(ITEM_KIND, String(t.item_kind)) || 'Chưa xếp nhóm' },
    { icon: Package, text: `${t.product_count ?? 0} mã hàng` },
    {
      icon: t.is_active ? CircleCheck : CircleX,
      text: t.is_active ? 'Đang dùng' : 'Ngừng dùng',
      tone: t.is_active ? ('ok' as const) : ('muted' as const),
    },
  ],
  columns: [
    {
      key: 'code',
      header: 'Tiền tố',
      width: 110,
      sortable: true,
      hideable: false,
      cell: (t) => <span className="font-semibold text-primary">{t.code}</span>,
    },
    {
      key: 'name',
      header: 'Loại mã',
      width: 240,
      sortable: true,
      hideable: false,
      cell: (t) => <span className="font-medium">{t.name}</span>,
    },
    {
      key: 'item_kind',
      header: 'Nhóm',
      width: 170,
      sortable: true,
      cell: (t) => labelOf(ITEM_KIND, String(t.item_kind)) || '—',
    },
    {
      key: 'code_rule',
      header: 'Quy tắc sinh mã',
      width: 230,
      sortable: true,
      cell: (t) => labelOf(ITEM_CODE_RULE, String(t.code_rule)),
    },
    {
      key: 'product_count',
      header: 'Số mã hàng',
      width: 120,
      align: 'right',
      cell: (t) => (t.product_count ?? 0).toLocaleString('vi-VN'),
    },
    {
      key: 'is_stocked',
      header: 'Nhập kho',
      width: 110,
      cell: (t) => (t.is_stocked ? 'Có' : 'Không'),
    },
    {
      key: 'create_until',
      header: 'Tạo mã mới tới',
      width: 140,
      cell: (t) => (t.create_until ? formatDate(t.create_until) : '—'),
    },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 130,
      sortable: true,
      cell: (t) => <Badge variant={t.is_active ? 'default' : 'secondary'}>{t.is_active ? 'Đang dùng' : 'Ngừng'}</Badge>,
    },
    {
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (t) => formatDateTime(t.updated_at) || '',
    },
  ],
  formFields: [
    {
      name: 'code',
      label: 'Tiền tố mã',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      placeholder: 'VD: CPT, NHG, NAP',
      hint: 'Viết hoa, không khoảng trắng. Không sửa được sau khi tạo: tiền tố đã gắn vào mã hàng thật.',
    },
    { name: 'name', label: 'Tên loại mã', type: 'text', required: true, placeholder: 'VD: Chai PET tròn' },
    { name: 'item_kind', label: 'Nhóm', type: 'select', required: true, options: kindOptions, defaultValue: 3 },
    {
      name: 'code_rule',
      label: 'Quy tắc sinh mã',
      type: 'select',
      required: true,
      options: ruleOptions,
      defaultValue: 1,
      hint: 'Tiền tố + 4 số cuối mã HH dùng cho nhãn, túi, NDT, hộp riêng, BTPCT.',
    },
    { name: 'number_width', label: 'Số chữ số phần số chạy', type: 'number', defaultValue: 4 },
    {
      name: 'is_stocked',
      label: 'Nhập kho',
      type: 'switch',
      defaultValue: true,
      hint: 'Tắt với mã chi phí (CPNK, PPT, PĐG): không nhập kho, không có tồn.',
    },
    {
      name: 'name_pattern',
      label: 'Mẫu tên nội bộ',
      type: 'textarea',
      fullWidth: true,
      placeholder: 'VD: Chai + chất liệu + hình dạng + cổ + size cổ + thể tích + (trọng lượng g) + màu',
      hint: 'Ghi để người khai đặt tên đúng; tự ghép tên theo mẫu làm ở bước sau.',
    },
    {
      name: 'create_until',
      label: 'Tạo mã mới tới ngày',
      type: 'date',
      nullWhenEmpty: true,
      hint: 'Quá ngày này thì không tạo mã mới theo loại này nữa; mã cũ và chứng từ cũ không đổi. Để trống = không hạn.',
    },
    { name: 'sort_order', label: 'Thứ tự', type: 'number', defaultValue: 0 },
    { name: 'note', label: 'Ghi chú', type: 'textarea', fullWidth: true },
    { name: 'is_active', label: 'Đang dùng', type: 'switch', defaultValue: true },
  ],
  tabs: [
    {
      key: 'attributes',
      label: 'Bộ thuộc tính',
      render: (t) => <CodeTypeAttributesEditor typeId={t.id} />,
    },
  ],
}
