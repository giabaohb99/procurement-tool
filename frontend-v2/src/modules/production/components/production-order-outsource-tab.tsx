import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable } from '@/shared/data-table'
import { buildOutsourceOrderColumns } from '../config/outsource-order-columns'
import type { OutsourceOrder } from '../types/outsource-order'

interface ProductionOrderOutsourceTabProps {
  rows: OutsourceOrder[] | undefined
  isLoading: boolean
  isError: boolean
  /** Người xem không có `outsource_order.read` — nói rõ thay vì để bảng rỗng như "chưa có lệnh". */
  forbidden: boolean
}

/** Tab *Lệnh gia công* của đơn sản xuất: mọi lệnh lập từ các dòng của đơn (kể cả lệnh đã hủy), bấm dòng mở lệnh. */
export function ProductionOrderOutsourceTab({ rows, isLoading, isError, forbidden }: ProductionOrderOutsourceTabProps) {
  const navigate = useNavigate()
  const columns = useMemo(() => buildOutsourceOrderColumns({ compact: true }), [])
  if (forbidden) return <p className="text-sm text-muted-foreground">Bạn chưa được cấp quyền xem lệnh gia công.</p>
  return (
    <div className="h-[420px]">
      <DataTable
        fillHeight
        columns={columns}
        rows={rows}
        getRowId={(r) => r.id}
        onRowClick={(r) => navigate(appRoutes.production.outsourceOrderDetail(r.id))}
        getRowHref={(r) => appRoutes.production.outsourceOrderDetail(r.id)}
        isLoading={isLoading}
        isError={isError}
        emptyMessage="Đơn chưa có lệnh gia công nào. Lập lệnh từ tab Hàng hóa."
        storageKey="production.production-order-outsource"
      />
    </div>
  )
}
