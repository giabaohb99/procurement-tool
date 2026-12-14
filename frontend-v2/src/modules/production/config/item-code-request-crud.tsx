import { FileDown } from 'lucide-react'

import { PermissionGate } from '@/core/authorization/permission-gate'
import { appRoutes } from '@/shared/constants/app-routes'
import {
  ITEM_CODE_REQUEST_REASON,
  ITEM_CODE_REQUEST_STATUS,
  ITEM_CODE_REQUEST_STATUS_CODE,
  labelOf,
} from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { formatDateTime } from '@/shared/utils/format-date'
import { ITEM_CODE_REQUEST_API, itemCodeRequestApi } from '../api/item-code-request-api'
import type { ItemCodeRequest } from '../types/item-code-request'

const statusOptions = ITEM_CODE_REQUEST_STATUS.map((o) => ({ value: o.value, label: o.label }))
const reasonOptions = ITEM_CODE_REQUEST_REASON.map((o) => ({ value: o.value, label: o.label }))

/** Màu nhãn trạng thái: đã kích hoạt nổi, đã hủy mờ, còn lại trung tính. */
export function statusBadgeVariant(status: number): 'default' | 'secondary' | 'outline' | 'destructive' {
  if (status === ITEM_CODE_REQUEST_STATUS_CODE.ACTIVATED) return 'default'
  if (status === ITEM_CODE_REQUEST_STATUS_CODE.RETURNED) return 'destructive'
  if (status === ITEM_CODE_REQUEST_STATUS_CODE.CANCELLED) return 'outline'
  return 'secondary'
}

/**
 * Danh sách phiếu khai mã mới (kế hoạch 261128 P2, CN-SX-03). Lập và xem phiếu ở trang riêng (sổ `/ui` C-02) vì phiếu có bộ
 * thuộc tính đổi theo loại mã và các nút chuyển trạng thái — không dùng biểu mẫu CRUD chung.
 */
export const ITEM_CODE_REQUEST_CRUD_CONFIG: CrudConfig<ItemCodeRequest> = {
  entity: 'item_code_request',
  title: 'Khai báo mã mới',
  description:
    'Đề xuất mã mới, duyệt, rồi Kế toán tạo mã trên MISA và ghi mã về. Mã chỉ có trong danh mục khi phiếu đã kích hoạt.',
  unitLabel: 'phiếu',
  apiPath: ITEM_CODE_REQUEST_API,
  storageKey: 'production.item-code-requests',
  listRoute: appRoutes.production.itemCodeRequests,
  createRoute: appRoutes.production.itemCodeRequestNew,
  detailRoute: (id) => appRoutes.production.itemCodeRequestDetail(id),
  searchParam: 'search',
  searchPlaceholder: 'Tìm số phiếu, tên, mã MISA…',
  quickFilters: [
    { key: 'status', label: 'Trạng thái', type: 'select', options: statusOptions },
    { key: 'reason_kind', label: 'Lý do', type: 'select', options: reasonOptions },
  ],
  renderToolbarExtra: () => (
    <PermissionGate entity="item_code_request" action="export">
      <Button type="button" variant="outline" onClick={() => void itemCodeRequestApi.exportForMisa()}>
        <FileDown />
        Xuất phiếu chờ mã MISA
      </Button>
    </PermissionGate>
  ),
  getItemName: (r) => `${r.code} — ${r.name}`,
  columns: [
    {
      key: 'code',
      header: 'Số phiếu',
      width: 130,
      sortable: true,
      hideable: false,
      cell: (r) => <span className="font-semibold text-primary">{r.code}</span>,
    },
    {
      key: 'code_type_id',
      header: 'Loại mã',
      width: 110,
      cell: (r) => <span title={r.code_type_name}>{r.code_type_code || '—'}</span>,
    },
    { key: 'name', header: 'Tên đề xuất', width: 300, wrap: true, sortable: true, cell: (r) => r.name },
    { key: 'proposed_code', header: 'Mã gợi ý', width: 120, cell: (r) => r.proposed_code || '—' },
    {
      key: 'misa_code',
      header: 'Mã MISA',
      width: 120,
      sortable: true,
      cell: (r) => (r.misa_code ? <span className="font-medium">{r.misa_code}</span> : '—'),
    },
    {
      key: 'status',
      header: 'Trạng thái',
      width: 130,
      sortable: true,
      cell: (r) => (
        <Badge variant={statusBadgeVariant(r.status)}>{labelOf(ITEM_CODE_REQUEST_STATUS, String(r.status))}</Badge>
      ),
    },
    { key: 'requester_name', header: 'Người khai', width: 170, cell: (r) => r.requester_name || '—' },
    {
      key: 'created_at',
      header: 'Ngày lập',
      width: 150,
      sortable: true,
      sortDescFirst: true,
      cell: (r) => formatDateTime(r.created_at) || '',
    },
  ],
  formFields: [],
}
