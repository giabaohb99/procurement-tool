import { Warehouse } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { RequestGoods } from '../additions/request-goods'
import { useRequestReceipts } from '../hooks/use-production-requests'
import type { ProductionRequestLine, RequestReceipt } from '../types/production-request'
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

/**
 * Thẻ *Nhập kho* của Yêu cầu: hàng đang tới đâu, vẽ theo từng sản phẩm; bảng từng phiếu kho gập bên dưới, cần tra mới mở. Chỉ xem,
 * không mở phiếu kho.
 */
export function RequestReceiptsCard({ requestId, lines }: { requestId: number; lines: ProductionRequestLine[] }) {
  return (
    <LazyCard title="Nhập kho" icon={Warehouse} actions={<RequestReceiptsCount requestId={requestId} />}>
      {() => <RequestReceiptsBody requestId={requestId} lines={lines} />}
    </LazyCard>
  )
}

/** Số phiếu ở đầu thẻ, chung một lần gọi với bảng bên dưới. */
function RequestReceiptsCount({ requestId }: { requestId: number }) {
  const { data } = useRequestReceipts(requestId)
  return data && <span className="text-sm text-muted-foreground">{data.doc_count} phiếu</span>
}

function RequestReceiptsBody({ requestId, lines }: { requestId: number; lines: ProductionRequestLine[] }) {
  const { data, isError } = useRequestReceipts(requestId)
  if (isError) return <RequestReceiptsTable requestId={requestId} />
  return (
    <div className="space-y-3">
      <RequestGoods lines={lines} items={data?.items} />
      {data && data.items.length > 0 && (
        <details className="text-sm">
          <summary className="cursor-pointer font-medium text-primary">Xem từng phiếu kho ({data.doc_count})</summary>
          <div className="mt-2"><RequestReceiptsTable requestId={requestId} /></div>
        </details>
      )}
    </div>
  )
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
