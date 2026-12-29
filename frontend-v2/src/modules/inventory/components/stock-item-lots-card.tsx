import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { COMPACT_PAGE_SIZE, COMPACT_PAGINATION } from '@/shared/data-table'
import { DataTablePagination } from '@/shared/data-table/data-table-pagination'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { Card } from '@/shared/ui/card'
import { Skeleton } from '@/shared/ui/skeleton'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { useStockItemLots } from '../hooks/use-stock-matrix'
import type { StockItemParams } from '../types/stock-matrix'
import { qtyText, toNum } from '../utils/stock-matrix'
import { toServerSort } from '../utils/lot-list'
import { ExpiryCell } from './expiry-cell'
import { SortableTh } from './sortable-th'
import { MiniTable, QtyCell, TOTAL_CELL_CLASS } from './stock-matrix-cells'

const SORT_KEYS: ReadonlySet<string> = new Set(['lot_no', 'supplier', 'exp_date', 'warehouse', 'qty'])

interface StockItemLotsCardProps {
  productCode: string
  unitName?: string
  /** Kho, công ty, thương hiệu đầu trang; thẻ này là tồn hiện tại nên không theo kỳ. */
  filters: StockItemParams
}

/**
 * Thẻ *Các lô của mã này* (plan 261229 mục 3.3): mỗi lô ở một kho một dòng, máy chủ phân trang. Dòng *Chưa ghi lô* và *Tổng* là của
 * mọi trang, để tổng của thẻ luôn bằng tồn của mã. Mặc định hạn dùng gần trước. Bấm dòng mở chi tiết lô.
 */
export function StockItemLotsCard({ productCode, unitName = '', filters }: StockItemLotsCardProps) {
  const navigate = useNavigate()
  const tableSort = useUrlSort('lots.')
  const sort = toServerSort(tableSort.sortBy, tableSort.sortDir, SORT_KEYS)
  const params = { ...filters, ...(sort ? { sort } : {}) }
  const [pageSize, setPageSize] = useState<number>(COMPACT_PAGE_SIZE)
  const [page, setPage] = usePageResetOnFilterChange([productCode, params, pageSize])
  const { data, isLoading, isError, error } = useStockItemLots(productCode, { ...params, page, page_size: pageSize })
  const noLot = toNum(data?.no_lot_qty) ?? 0
  const manyPages = (data?.total ?? 0) > pageSize

  return (
    <Card className="mt-3 gap-0 p-4" data-testid="item-lots">
      <div className="flex flex-wrap items-baseline gap-x-2">
        <b className="text-sm">Các lô của mã này</b>
        {data && data.lot_count > 0 && (
          <span className="text-xs text-muted-foreground">{data.lot_count.toLocaleString('vi-VN')} lô còn hàng</span>
        )}
      </div>
      {isLoading ? (
        <Skeleton className="mt-2 h-24 w-full" />
      ) : isError ? (
        <p className="mt-2 text-sm text-destructive">Không tải được các lô: {extractErrorMessage(error)}</p>
      ) : !data || data.lot_count === 0 ? (
        <p className="mt-2 text-sm text-muted-foreground">
          Mã này chưa ghi lô nào.
          {noLot !== 0 && ` Tồn ${qtyText(noLot)}${unitName ? ` ${unitName}` : ''} đều chưa ghi lô.`}
        </p>
      ) : (
        <>
          <MiniTable
            head={
              <tr>
                <SortableTh label="Số lô" sortKey="lot_no" sort={tableSort} />
                <SortableTh label="Nơi làm ra" sortKey="supplier" sort={tableSort} />
                <SortableTh label="Hạn dùng" sortKey="exp_date" sort={tableSort} />
                <SortableTh label="Kho" sortKey="warehouse" sort={tableSort} />
                <SortableTh label="Tồn" sortKey="qty" sort={tableSort} align="right" descFirst />
              </tr>
            }
          >
            {data.items.map((row) => (
              <tr
                key={`${row.lot_id}|${row.warehouse?.id ?? ''}`}
                className="cursor-pointer hover:bg-accent/50"
                onClick={() => navigate(appRoutes.inventory.stockLot(row.lot_id))}
              >
                <td>
                  <Link
                    to={appRoutes.inventory.stockLot(row.lot_id)}
                    className="font-semibold whitespace-nowrap text-primary hover:underline"
                    onClick={(event) => event.stopPropagation()}
                  >
                    {row.lot_no}
                  </Link>
                </td>
                <td>{row.supplier?.name ?? <span className="text-muted-foreground">Chưa ghi</span>}</td>
                <td>
                  {row.exp_date ? <ExpiryCell exp={row.exp_date} /> : <span className="text-muted-foreground">Chưa ghi</span>}
                </td>
                <td>{row.warehouse?.name ?? ''}</td>
                <td className="text-right">
                  <QtyCell value={row.qty} />
                </td>
              </tr>
            ))}
            {noLot !== 0 && (
              <tr className="text-muted-foreground">
                <td colSpan={4}>Chưa ghi lô</td>
                <td className="text-right">
                  <QtyCell value={data.no_lot_qty} />
                </td>
              </tr>
            )}
            <tr className="bg-sky-50 dark:bg-sky-950/40">
              <td colSpan={4}>
                <b>Tổng</b>
                {manyPages && ' (mọi trang)'}
              </td>
              <td className="text-right">
                <QtyCell value={data.total_qty} className={TOTAL_CELL_CLASS} />
              </td>
            </tr>
          </MiniTable>
          <DataTablePagination
            {...COMPACT_PAGINATION}
            page={page}
            pageSize={pageSize}
            total={data.total}
            onPageChange={setPage}
            onPageSizeChange={setPageSize}
            unitLabel="dòng"
          />
        </>
      )}
    </Card>
  )
}
