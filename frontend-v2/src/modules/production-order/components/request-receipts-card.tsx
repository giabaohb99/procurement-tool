import { PackageCheck } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { useRequestReceipts } from '../hooks/use-production-requests'
import type { RequestReceipt } from '../types/production-request'
import { LazyCard } from './lazy-card'

const COLUMNS: DataTableColumn<RequestReceipt>[] = [
  { key: 'doc_date', header: 'Ngày', width: 110, cell: (row) => formatDate(row.doc_date) },
  {
    key: 'stock_doc_code',
    header: 'Số phiếu',
    width: 130,
    hideable: false,
    cell: (row) => <span className="font-semibold">{row.stock_doc_code}</span>,
  },
  { key: 'kind', header: 'Loại', width: 150, cell: (row) => row.kind_label },
  { key: 'product_code', header: 'Mã hàng', width: 120, cell: (row) => row.product_code },
  {
    key: 'qty',
    header: 'Số lượng',
    width: 110,
    align: 'right',
    cell: (row) => <span className="tabular-nums">{formatQuantity(row.qty)}</span>,
  },
  { key: 'lot_no', header: 'Số lô', width: 130, cell: (row) => row.lot_no },
  { key: 'warehouse_label', header: 'Kho', width: 220, wrap: true, cell: (row) => row.warehouse_label },
  {
    key: 'order_code',
    header: 'Đơn hàng',
    width: 140,
    cell: (row) =>
      row.order_id ? (
        <RowLink to={appRoutes.production.orderDetail(row.order_id)}>{row.order_code}</RowLink>
      ) : (
        row.order_code
      ),
  },
]

/** Thẻ *Nhập kho* của Yêu cầu: các lần nhập đã vào sổ của mọi đơn làm cho yêu cầu này. Chỉ xem, không mở phiếu kho. */
export function RequestReceiptsCard({ requestId }: { requestId: number }) {
  return (
    <LazyCard title="Nhập kho" icon={PackageCheck} actions={<RequestReceiptsCount requestId={requestId} />}>
      {() => <RequestReceiptsTable requestId={requestId} />}
    </LazyCard>
  )
}

/** Số phiếu ở đầu thẻ, chung một lần gọi với bảng bên dưới. */
function RequestReceiptsCount({ requestId }: { requestId: number }) {
  const { data } = useRequestReceipts(requestId)
  return data && <span className="text-sm text-muted-foreground">{data.doc_count} phiếu</span>
}

function RequestReceiptsTable({ requestId }: { requestId: number }) {
  const { data, isLoading, isError } = useRequestReceipts(requestId)
  return (
    <div className="space-y-2">
      <DataTable
        columns={COLUMNS}
        rows={data?.items}
        getRowId={(row) => `${row.stock_doc_code}-${row.order_code}-${row.product_code}-${row.lot_no}`}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        emptyMessage="Chưa có lần nhập kho nào."
        errorMessage="Không tải được các lần nhập kho."
        storageKey="production-request-receipts"
      />
      {data && !data.can_open_order && (
        <p className="text-xs text-muted-foreground">Kinh doanh thấy danh sách, không mở được phiếu kho.</p>
      )}
    </div>
  )
}
