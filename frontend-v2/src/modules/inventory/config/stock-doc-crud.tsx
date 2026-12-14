import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_DOC_STATUS, STOCK_DOC_STATUS_CODE, labelOf } from '@/shared/constants/statuses'
import type { CrudConfig } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { formatDate, formatDateTime } from '@/shared/utils/format-date'
import { STOCK_DOC_API } from '../api/stock-doc-api'
import type { StockDoc } from '../types/stock-doc'

const statusOptions = STOCK_DOC_STATUS.map((o) => ({ value: o.value, label: o.label }))

export function stockDocStatusVariant(status: number): 'default' | 'secondary' | 'outline' | 'destructive' {
  if (status === STOCK_DOC_STATUS_CODE.POSTED) return 'default'
  if (status === STOCK_DOC_STATUS_CODE.CANCELLED) return 'outline'
  if (status === STOCK_DOC_STATUS_CODE.RETURNED) return 'destructive'
  return 'secondary'
}

/** "VTBB_DEGO → KHO_HL", hoặc một kho khi phiếu chỉ một chiều. */
export function describeWarehouses(doc: Pick<StockDoc, 'from_warehouse_code' | 'to_warehouse_code'>): string {
  const { from_warehouse_code: from, to_warehouse_code: to } = doc
  if (from && to) return `${from} → ${to}`
  return from || to || '—'
}

/**
 * Danh sách phiếu kho (kế hoạch 261128 P3). Lập và xem phiếu ở trang riêng vì phiếu có bảng dòng và nút ghi sổ — không dùng
 * biểu mẫu CRUD chung.
 */
export const STOCK_DOC_CRUD_CONFIG: CrudConfig<StockDoc> = {
  entity: 'stock_doc',
  title: 'Phiếu kho',
  description:
    'Nhập khác, xuất ngoài sản xuất, chuyển kho, chuyển công ty, đầu kỳ. Lập nháp, Trưởng bộ phận duyệt, rồi Điều phối kho ghi sổ; tồn tính riêng từng công ty sở hữu.',
  unitLabel: 'phiếu',
  apiPath: STOCK_DOC_API,
  storageKey: 'inventory.stock-docs',
  listRoute: appRoutes.inventory.stockDocs,
  createRoute: appRoutes.inventory.stockDocNew,
  detailRoute: (id) => appRoutes.inventory.stockDocDetail(id),
  searchParam: 'search',
  searchPlaceholder: 'Tìm số phiếu, lý do, người nhận…',
  quickFilters: [{ key: 'status', label: 'Trạng thái', type: 'select', options: statusOptions }],
  getItemName: (r) => r.code,
  columns: [
    {
      key: 'code',
      header: 'Số phiếu',
      width: 120,
      sortable: true,
      hideable: false,
      cell: (r) => <span className="font-semibold text-primary">{r.code}</span>,
    },
    { key: 'doc_date', header: 'Ngày', width: 110, sortable: true, cell: (r) => formatDate(r.doc_date) },
    { key: 'txn_type_id', header: 'Loại giao dịch', width: 200, cell: (r) => r.txn_type_name },
    { key: 'warehouses', header: 'Kho', width: 220, cell: (r) => describeWarehouses(r) },
    {
      key: 'company_id',
      header: 'Công ty sở hữu',
      width: 150,
      cell: (r) => (r.is_company_transfer && r.counter_company_name ? `${r.counter_company_name} → ${r.company_name}` : r.company_name || '—'),
    },
    { key: 'department_name', header: 'Bộ phận YC', width: 160, cell: (r) => r.department_name || '—' },
    {
      key: 'status',
      header: 'Trạng thái',
      width: 120,
      sortable: true,
      cell: (r) => <Badge variant={stockDocStatusVariant(r.status)}>{labelOf(STOCK_DOC_STATUS, String(r.status))}</Badge>,
    },
    { key: 'requester', header: 'Nhân sự YC', width: 160, cell: (r) => r.requester || r.creator_name || '—' },
    { key: 'approver_name', header: 'Người duyệt', width: 160, cell: (r) => r.approver_name || '—' },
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
