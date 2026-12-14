import { CircleCheck, CircleX, Hash, ListChecks } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { ATTRIBUTE_DATA_TYPE, ATTRIBUTE_DATA_TYPE_CODE, labelOf } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDateTime } from '@/shared/utils/format-date'
import { AttributeOptionsEditor } from '../components/attribute-options-editor'
import { RecordSidePanel } from '../components/record-side-panel'
import type { Attribute } from '../types/item-master'

const typeOptions = ATTRIBUTE_DATA_TYPE.map((o) => ({ value: Number(o.value), label: o.label }))

/**
 * Từ điển THUỘC TÍNH dùng chung cho mọi loại mã (Cổ chai, Thể tích, Màu, Hàm lượng...). Loại mã chọn thuộc tính nào hiện
 * trên form ở tab "Bộ thuộc tính" của loại mã. Thuộc tính kiểu chọn có tab "Giá trị chọn".
 */
export const ATTRIBUTE_CRUD_CONFIG: CrudConfig<Attribute> = {
  entity: 'item_group',
  auditEntity: 'attribute',
  title: 'Thuộc tính mã hàng',
  description: 'Từ điển thuộc tính dùng chung; mỗi loại mã chọn thuộc tính nào hiện trên form mã hàng.',
  unitLabel: 'thuộc tính',
  apiPath: '/api/attributes',
  storageKey: 'production.attributes',
  listRoute: appRoutes.production.attributes,
  createRoute: appRoutes.production.attributeNew,   // sổ `/ui` C-02: thêm mới là trang riêng
  detailRoute: (id) => appRoutes.production.attributeDetail(id),
  sidePanel: (a) => <RecordSidePanel entity="attribute" entityId={a.id} />,   // UX-02
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên thuộc tính…',
  defaultSort: { by: 'sort_order', dir: 'asc' },
  quickFilters: [
    {
      key: 'data_type',
      label: 'Kiểu',
      type: 'select',
      options: ATTRIBUTE_DATA_TYPE.map((o) => ({ value: o.value, label: o.label })),
    },
  ],
  getItemName: (a) => `${a.name} (${a.code})`,
  deleteWarning: 'Chỉ xóa được thuộc tính chưa có giá trị trên mã hàng nào; đã dùng thì chuyển sang ngừng dùng.',
  chips: (a) => [
    { icon: Hash, text: a.code, tone: 'code' as const },
    { icon: ListChecks, text: labelOf(ATTRIBUTE_DATA_TYPE, String(a.data_type)) },
    {
      icon: a.is_active ? CircleCheck : CircleX,
      text: a.is_active ? 'Đang dùng' : 'Ngừng dùng',
      tone: a.is_active ? ('ok' as const) : ('muted' as const),
    },
  ],
  columns: [
    {
      key: 'name',
      header: 'Thuộc tính',
      width: 260,
      sortable: true,
      hideable: false,
      cell: (a) => <span className="font-medium">{a.name}</span>,
    },
    { key: 'code', header: 'Mã', width: 180, sortable: true, cell: (a) => <span className="text-primary">{a.code}</span> },
    {
      key: 'data_type',
      header: 'Kiểu',
      width: 160,
      sortable: true,
      cell: (a) => labelOf(ATTRIBUTE_DATA_TYPE, String(a.data_type)),
    },
    { key: 'unit_label', header: 'Đơn vị', width: 100, cell: (a) => a.unit_label || '—' },
    {
      key: 'option_count',
      header: 'Giá trị chọn',
      width: 120,
      align: 'right',
      cell: (a) => (a.data_type === ATTRIBUTE_DATA_TYPE_CODE.SELECT ? (a.option_count ?? 0) : '—'),
    },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 130,
      sortable: true,
      cell: (a) => <Badge variant={a.is_active ? 'default' : 'secondary'}>{a.is_active ? 'Đang dùng' : 'Ngừng'}</Badge>,
    },
    {
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (a) => formatDateTime(a.updated_at) || '',
    },
  ],
  formFields: [
    { name: 'name', label: 'Tên thuộc tính', type: 'text', required: true, placeholder: 'VD: Cổ chai' },
    {
      name: 'code',
      label: 'Mã thuộc tính',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      placeholder: 'VD: co_chai',
      hint: 'Chữ không dấu, số, gạch dưới. Không sửa được sau khi tạo (dùng làm khóa khi nạp dữ liệu).',
    },
    {
      name: 'data_type',
      label: 'Kiểu giá trị',
      type: 'select',
      required: true,
      readonlyOnEdit: true,
      options: typeOptions,
      defaultValue: 1,
      hint: 'Không đổi được sau khi tạo: giá trị đã lưu theo kiểu cũ.',
    },
    { name: 'unit_label', label: 'Đơn vị hiển thị', type: 'text', placeholder: 'VD: ml, g, %, mm' },
    { name: 'sort_order', label: 'Thứ tự', type: 'number', defaultValue: 0 },
    { name: 'is_filterable', label: 'Dùng để lọc', type: 'switch', defaultValue: true },
    { name: 'note', label: 'Ghi chú', type: 'text', fullWidth: true },
    { name: 'is_active', label: 'Đang dùng', type: 'switch', defaultValue: true },
  ],
  tabs: [
    {
      key: 'options',
      label: 'Giá trị chọn',
      render: (a) =>
        a.data_type === ATTRIBUTE_DATA_TYPE_CODE.SELECT ? (
          <AttributeOptionsEditor attributeId={a.id} />
        ) : (
          <p className="rounded-md border border-dashed p-6 text-center text-sm text-muted-foreground">
            Chỉ thuộc tính kiểu <b>Chọn từ danh sách</b> mới có giá trị chọn.
          </p>
        ),
    },
  ],
}
