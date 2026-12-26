import { PackageCheck } from 'lucide-react'
import type { ReactNode } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { isReceiptOffline } from '../api/production-receipt-api'
import { labText } from '../config/production-receipt-kinds'
import { useOrderReceipts } from '../hooks/use-production-receipts'
import type { OrderReceipt } from '../types/production-receipt'
import { formatQty } from '../utils/format-qty'
import { CardEmpty, LazyCard } from './lazy-card'

const COLUMNS: DataTableColumn<OrderReceipt>[] = [
  { key: 'doc_date', header: 'Ngày', width: 110, cell: (row) => formatDate(row.doc_date) },
  {
    key: 'stock_doc_code',
    header: 'Số phiếu',
    width: 220,
    hideable: false,
    wrap: true,
    cell: (row) => (
      <div>
        {row.stock_doc_code ? (
          <span className="font-semibold">{row.stock_doc_code}</span>
        ) : (
          <span className="text-muted-foreground">chưa có</span>
        )}
        {(row.state === 1 || row.state === 4) && (
          //  `inline-block` để vạch gạch ngang của lần đã bỏ không kẻ qua câu lỗi.
          <p className="inline-block text-xs text-destructive">{row.sync_error || 'Chưa vào sổ kho'}</p>
        )}
      </div>
    ),
  },
  { key: 'kind', header: 'Loại', width: 150, cell: (row) => row.kind_label },
  { key: 'warehouse_label', header: 'Kho', width: 230, wrap: true, cell: (row) => row.warehouse_label },
  { key: 'product_code', header: 'Mã hàng', width: 110, cell: (row) => row.product_code },
  {
    key: 'qty',
    header: 'Số lượng',
    width: 110,
    align: 'right',
    cell: (row) => <span className="tabular-nums">{formatQty(row.qty)}</span>,
  },
  { key: 'lot_no', header: 'Số lô', width: 130, cell: (row) => row.lot_no },
  {
    key: 'lab_result',
    header: 'Lab',
    width: 150,
    wrap: true,
    cell: (row) => {
      const lab = labText(row.lab_result, row.lab_resolved, row.lab_sent_date)
      return (
        lab && (
          <Badge variant="outline" className={cn('border-transparent whitespace-normal', TONE_CLASS[lab.tone])}>
            {lab.text}
          </Badge>
        )
      )
    },
  },
  { key: 'invoice_no', header: 'Số hóa đơn', width: 130, cell: (row) => row.invoice_no },
]

interface ProductionReceiptCardProps {
  orderId: number
  /** Mở popup dòng của đúng dòng sản phẩm; chưa truyền thì bấm dòng không làm gì. */
  onOpenLine?: (lineId: number) => void
  /** Nút riêng ở đầu thẻ, ví dụ *Danh sách nhận hàng*. */
  actions?: ReactNode
}

/** Thẻ 4 *Nhập kho* của chi tiết đơn (M7): mọi lần nhập của các dòng, chỉ xem. Ghi và sửa trong popup dòng. */
export function ProductionReceiptCard({ orderId, onOpenLine, actions }: ProductionReceiptCardProps) {
  return (
    <LazyCard
      title="Nhập kho"
      icon={PackageCheck}
      actions={
        <>
          <ReceiptCount orderId={orderId} />
          {actions}
        </>
      }
    >
      {() => (isReceiptOffline() ? <CardEmpty>Phần nhập kho chưa nối máy chủ.</CardEmpty> : <ReceiptTable orderId={orderId} onOpenLine={onOpenLine} />)}
    </LazyCard>
  )
}

/** Số lần nhập ở đầu thẻ, chung một lần gọi với bảng bên dưới. */
function ReceiptCount({ orderId }: { orderId: number }) {
  const { data } = useOrderReceipts(orderId)
  return data && <span className="text-sm text-muted-foreground">{data.active_count} phiếu</span>
}

function ReceiptTable({ orderId, onOpenLine }: ProductionReceiptCardProps) {
  const { data, isLoading, isError } = useOrderReceipts(orderId)
  return (
    <div className="space-y-2">
      <DataTable
        columns={COLUMNS}
        rows={data?.items}
        getRowId={(row) => row.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        emptyMessage="Chưa có lần nhập kho nào."
        errorMessage="Không tải được các lần nhập kho."
        storageKey="production-order-receipts"
        rowClassName={(row) => (row.is_cancelled ? 'text-muted-foreground line-through' : undefined)}
        onRowClick={onOpenLine && ((row) => onOpenLine(row.order_line_id))}
      />
      <p className="text-xs text-muted-foreground">
        Bấm một dòng để mở chi tiết dòng sản phẩm, ghi thêm lần nhập, kết quả Lab hoặc số hóa đơn.
      </p>
    </div>
  )
}
