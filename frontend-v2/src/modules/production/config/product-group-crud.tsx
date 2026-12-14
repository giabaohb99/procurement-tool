import { CircleCheck, CircleX, Hash } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDateTime } from '@/shared/utils/format-date'
import { RecordSidePanel } from '../components/record-side-panel'
import type { ProductGroup } from '../types/product'

/**
 * Danh mục **Nhóm VTHH** (kế hoạch 261207, theo mẫu danh mục thuộc tính VTHH của MISA AMIS). Một mã hàng gắn được nhiều
 * nhóm ở ô Nhóm VTHH của trang sản phẩm. Nhóm đã gắn mã thì không xóa, chỉ ngừng dùng.
 */
export const PRODUCT_GROUP_CRUD_CONFIG: CrudConfig<ProductGroup> = {
  entity: 'item_group',
  auditEntity: 'product_group',
  title: 'Nhóm VTHH',
  description: 'Nhóm vật tư hàng hóa; một mã hàng thuộc được nhiều nhóm.',
  unitLabel: 'nhóm VTHH',
  apiPath: '/api/product-groups',
  storageKey: 'production.product-groups',
  listRoute: appRoutes.production.productGroups,
  createRoute: appRoutes.production.productGroupNew,
  detailRoute: (id) => appRoutes.production.productGroupDetail(id),
  sidePanel: (g) => <RecordSidePanel entity="product_group" entityId={g.id} />,
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên nhóm…',
  defaultSort: { by: 'sort_order', dir: 'asc' },
  getItemName: (g) => `${g.name} (${g.code})`,
  deleteWarning: 'Chỉ xóa được nhóm chưa gắn mã hàng nào; đã gắn thì chuyển sang ngừng dùng.',
  chips: (g) => [
    { icon: Hash, text: g.code, tone: 'code' as const },
    { text: `${g.product_count ?? 0} mã hàng` },
    {
      icon: g.is_active ? CircleCheck : CircleX,
      text: g.is_active ? 'Đang dùng' : 'Ngừng dùng',
      tone: g.is_active ? ('ok' as const) : ('muted' as const),
    },
  ],
  columns: [
    {
      key: 'name',
      header: 'Nhóm VTHH',
      width: 260,
      sortable: true,
      hideable: false,
      cell: (g) => <span className="font-medium">{g.name}</span>,
    },
    { key: 'code', header: 'Mã nhóm', width: 160, sortable: true, cell: (g) => <span className="text-primary">{g.code}</span> },
    { key: 'product_count', header: 'Số mã hàng', width: 120, align: 'right', cell: (g) => g.product_count ?? 0 },
    { key: 'note', header: 'Ghi chú', width: 260, wrap: true, cell: (g) => g.note || '' },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 130,
      sortable: true,
      cell: (g) => <Badge variant={g.is_active ? 'default' : 'secondary'}>{g.is_active ? 'Đang dùng' : 'Ngừng'}</Badge>,
    },
    {
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (g) => formatDateTime(g.updated_at) || '',
    },
  ],
  formFields: [
    { name: 'name', label: 'Tên nhóm', type: 'text', required: true, placeholder: 'VD: Thành phẩm' },
    {
      name: 'code',
      label: 'Mã nhóm',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      placeholder: 'VD: TP',
      hint: 'Không sửa được sau khi tạo.',
    },
    { name: 'sort_order', label: 'Thứ tự', type: 'number', defaultValue: 0 },
    { name: 'is_active', label: 'Đang dùng', type: 'switch', defaultValue: true },
    { name: 'note', label: 'Ghi chú', type: 'text', fullWidth: true },
  ],
}
