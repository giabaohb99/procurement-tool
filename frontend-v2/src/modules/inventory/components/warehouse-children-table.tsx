import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'

import { DataTable } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { Card } from '@/shared/ui/card'
import { WAREHOUSE_COLUMNS } from '../config/warehouse-columns'
import { useStockWarehouses } from '../hooks/use-stock-catalog'

/** Cột *Thuộc kho tổng* bỏ đi: mọi dòng trong tab đều thuộc chính kho đang mở. */
const CHILD_COLUMNS = WAREHOUSE_COLUMNS.filter((column) => column.key !== 'parent_name')

/**
 * Tab Kho con của màn chi tiết kho tổng: các kho con TRỰC TIẾP, bấm dòng mở chi tiết kho con.
 *
 * Đọc danh mục kho đầy đủ đã có sẵn trong bộ nhớ (cùng nguồn với ô chọn kho của Phiếu kho, Tồn kho) rồi lọc theo
 * `parent_id` tại chỗ — danh mục chỉ vài chục kho, khỏi gọi thêm API.
 */
export function WarehouseChildrenTable({ parentId }: { parentId: number }) {
  const navigate = useNavigate()
  const { data, isLoading, isError } = useStockWarehouses()
  const children = useMemo(() => (data?.items ?? []).filter((w) => w.parent_id === parentId), [data?.items, parentId])

  return (
    <Card className="p-4">
      <DataTable
        columns={CHILD_COLUMNS}
        rows={data ? children : undefined}
        getRowId={(w) => w.id}
        isLoading={isLoading}
        isError={isError}
        onRowClick={(w) => navigate(appRoutes.inventory.warehouseDetail(w.id))}
        getRowHref={(w) => appRoutes.inventory.warehouseDetail(w.id)}
        storageKey="inventory.warehouse.children"
        emptyMessage="Kho tổng này chưa có kho con nào."
      />
    </Card>
  )
}
