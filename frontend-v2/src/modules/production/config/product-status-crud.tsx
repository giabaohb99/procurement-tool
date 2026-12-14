import { CircleCheck, CircleX, Hash, ShieldCheck } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDateTime } from '@/shared/utils/format-date'
import { RecordSidePanel } from '../components/record-side-panel'
import type { ProductStatusOption } from '../types/product'

/**
 * Bảng **quy định trạng thái mã hàng** (kế hoạch 261207). Bốn trạng thái dựng sẵn: Đang hoạt động, Tạm ngưng, Ngưng sử
 * dụng, Khác — sửa được tên và cờ, không xóa được. Người dùng khai thêm trạng thái khác ở đây.
 *
 * Hai cờ quyết định hành vi: *Còn chọn trên chứng từ* (mã ở trạng thái này có hiện trong ô chọn mã của YCMH, ĐMH...) và
 * *Cần duyệt* (chuyển SANG trạng thái này phải chờ người có quyền duyệt mã hàng).
 */
export const PRODUCT_STATUS_CRUD_CONFIG: CrudConfig<ProductStatusOption> = {
  entity: 'item_group',
  auditEntity: 'product_status',
  title: 'Trạng thái mã hàng',
  description: 'Quy định các trạng thái của mã hàng và trạng thái nào cần duyệt khi chuyển sang.',
  unitLabel: 'trạng thái',
  apiPath: '/api/product-statuses',
  storageKey: 'production.product-statuses',
  listRoute: appRoutes.production.productStatuses,
  createRoute: appRoutes.production.productStatusNew,
  detailRoute: (id) => appRoutes.production.productStatusDetail(id),
  sidePanel: (s) => <RecordSidePanel entity="product_status" entityId={s.id} />,
  searchParam: 'name',
  searchPlaceholder: 'Tìm theo tên trạng thái…',
  defaultSort: { by: 'sort_order', dir: 'asc' },
  getItemName: (s) => `${s.name} (${s.code})`,
  deleteWarning: 'Không xóa được trạng thái dựng sẵn, hay trạng thái đã có mã dùng hoặc có trong lịch sử.',
  chips: (s) => [
    { icon: Hash, text: s.code, tone: 'code' as const },
    ...(s.requires_approval ? [{ icon: ShieldCheck, text: 'Cần duyệt khi chuyển sang' }] : []),
    { text: s.allow_use ? 'Còn chọn trên chứng từ' : 'Không chọn trên chứng từ' },
    {
      icon: s.is_active ? CircleCheck : CircleX,
      text: s.is_active ? 'Đang dùng' : 'Ngừng dùng',
      tone: s.is_active ? ('ok' as const) : ('muted' as const),
    },
  ],
  columns: [
    {
      key: 'name',
      header: 'Trạng thái',
      width: 220,
      sortable: true,
      hideable: false,
      cell: (s) => <span className="font-medium">{s.name}</span>,
    },
    { key: 'code', header: 'Mã', width: 150, sortable: true, cell: (s) => <span className="text-primary">{s.code}</span> },
    {
      key: 'allow_use',
      header: 'Chọn trên chứng từ',
      width: 160,
      sortable: true,
      cell: (s) => (s.allow_use ? 'Có' : 'Không'),
    },
    {
      key: 'requires_approval',
      header: 'Cần duyệt',
      width: 120,
      sortable: true,
      cell: (s) => (s.requires_approval ? 'Có' : 'Không'),
    },
    { key: 'product_count', header: 'Số mã hàng', width: 120, align: 'right', cell: (s) => s.product_count ?? 0 },
    {
      key: 'is_active',
      header: 'Trạng thái',
      width: 130,
      sortable: true,
      cell: (s) => <Badge variant={s.is_active ? 'default' : 'secondary'}>{s.is_active ? 'Đang dùng' : 'Ngừng'}</Badge>,
    },
    {
      key: 'updated_at',
      header: 'Ngày cập nhật',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (s) => formatDateTime(s.updated_at) || '',
    },
  ],
  formFields: [
    { name: 'name', label: 'Tên trạng thái', type: 'text', required: true, placeholder: 'VD: Chờ đăng ký lưu hành' },
    {
      name: 'code',
      label: 'Mã trạng thái',
      type: 'text',
      required: true,
      readonlyOnEdit: true,
      placeholder: 'VD: WAIT_LICENSE',
      hint: 'Chữ không dấu viết hoa. Không sửa được sau khi tạo.',
    },
    {
      name: 'allow_use',
      label: 'Còn chọn được trên chứng từ',
      type: 'switch',
      defaultValue: true,
      hint: 'Tắt: mã ở trạng thái này không hiện trong ô chọn mã của chứng từ mới; chứng từ cũ giữ nguyên.',
    },
    {
      name: 'requires_approval',
      label: 'Cần duyệt khi chuyển sang',
      type: 'switch',
      defaultValue: false,
      hint: 'Bật: chuyển một mã sang trạng thái này phải chờ người có quyền duyệt mã hàng; mã giữ trạng thái cũ tới khi được duyệt.',
    },
    { name: 'sort_order', label: 'Thứ tự', type: 'number', defaultValue: 0 },
    { name: 'is_active', label: 'Đang dùng', type: 'switch', defaultValue: true },
    { name: 'note', label: 'Ghi chú', type: 'text', fullWidth: true },
  ],
}
