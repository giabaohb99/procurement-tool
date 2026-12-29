import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { COMPACT_PAGE_SIZE, COMPACT_PAGINATION, DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Badge } from '@/shared/ui/badge'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { formatDate } from '@/shared/utils/format-date'
import { useStockItemOrders } from '../hooks/use-stock-matrix'
import type { DocRef, Num, StockItemParams, StockItemPurchaseOrder } from '../types/stock-matrix'
import { qtyText, toNum } from '../utils/stock-matrix'
import { toServerSort } from '../utils/lot-list'
import { MoneyCell, TableLegend } from './stock-matrix-cells'

const SORT_KEYS: ReadonlySet<string> = new Set(['order_date', 'po_code', 'remaining_qty'])

function DocLinks({ docs, to }: { docs: DocRef[] | undefined; to: (id: number) => string }) {
  if (!docs || docs.length === 0) return null
  return (
    <span className="flex flex-wrap gap-x-2">
      {docs.map((d) => (
        <Link key={d.id} to={to(d.id)} className="text-primary hover:underline">
          {d.code}
        </Link>
      ))}
    </span>
  )
}

/** Số theo đơn vị của dòng đơn; `0` là số thật ở đây (chưa nhận), không để trống như ô tồn. */
function PoQty({ value, unit }: { value: Num; unit?: string }) {
  return (
    <span className="tabular-nums">
      {qtyText(value) || '0'}
      {unit ? ` ${unit}` : ''}
    </span>
  )
}

/** *Còn về* đổi sang đơn vị tồn khi đơn đặt theo đơn vị khác (5 Kg là 5.000 Gram); cùng đơn vị hay hết phần còn về thì rỗng. */
function remainingInStockUnit(order: StockItemPurchaseOrder, stockUnit: string): string {
  if (!qtyText(order.remaining_qty) || order.remaining_stock_qty === undefined) return ''
  if (order.remaining_stock_qty === null) return 'chưa quy đổi'
  const same = (order.unit_name ?? '').trim().toLowerCase() === stockUnit.trim().toLowerCase()
  return same || !stockUnit ? '' : `= ${qtyText(order.remaining_stock_qty)} ${stockUnit}`
}

/**
 * Thẻ *Đơn mua hàng có mã này*: máy chủ lọc theo Ngày đặt, xếp và phân trang (plan 261229 mục 5). Máy chủ báo người xem thiếu
 * quyền (`visible` là `false`), hoặc mã chưa có đơn nào mà không đang lọc, thì ẩn cả thẻ.
 */
export function StockItemOrdersCard({
  productCode,
  siteId,
  companyId,
  atSite,
  scopeName,
  unitName,
}: {
  productCode: string
  siteId?: number
  companyId?: number
  atSite: boolean
  scopeName: string
  /** Đơn vị tồn của mã. */
  unitName: string
}) {
  //  Khoảng Ngày đặt nằm trên đường dẫn, tên riêng để không lẫn với kỳ của trang (`date_from`).
  const [dateFrom] = useUrlParamState('po_from', '')
  const [dateTo] = useUrlParamState('po_to', '')
  const setUrlParams = useSetUrlParams()
  const setPeriod = (from: string, to: string) => setUrlParams({ po_from: from || null, po_to: to || null })
  const tableSort = useUrlSort('po.')
  const sort = toServerSort(tableSort.sortBy, tableSort.sortDir, SORT_KEYS)
  const params: StockItemParams = {
    ...(siteId ? { site_id: siteId } : {}),
    ...(companyId !== undefined ? { company_id: companyId } : {}),
    ...(dateFrom ? { date_from: dateFrom } : {}),
    ...(dateTo ? { date_to: dateTo } : {}),
    ...(sort ? { sort } : {}),
  }
  const [pageSize, setPageSize] = useState<number>(COMPACT_PAGE_SIZE)
  const [page, setPage] = usePageResetOnFilterChange([productCode, params, pageSize])
  const { data, isLoading, isError, error } = useStockItemOrders(productCode, { ...params, page, page_size: pageSize })
  const filtering = Boolean(dateFrom || dateTo)
  const columns = useMemo<DataTableColumn<StockItemPurchaseOrder>[]>(
    () => [
      {
        key: 'po_code',
        header: 'ĐMH',
        width: 130,
        hideable: false,
        sortable: true,
        cell: (o) => (
          <span className="flex flex-col items-start gap-0.5">
            <Link
              to={appRoutes.procurement.purchaseOrderDetail(o.po_id)}
              className="font-semibold text-primary hover:underline"
            >
              {o.po_code}
            </Link>
            {/*  Đơn đã đóng vẫn nằm trong bảng để xem lịch sử; nhãn cho biết vì sao *Còn về* là 0. */}
            {o.closed_label && (
              <Badge variant="outline" className="font-normal text-muted-foreground">
                {o.closed_label}
              </Badge>
            )}
          </span>
        ),
      },
      {
        key: 'supplier_name',
        header: 'Nhà cung cấp',
        width: 200,
        wrap: true,
        cell: (o) => o.supplier_name ?? '',
      },
      {
        key: 'order_date',
        header: 'Ngày đặt',
        width: 110,
        sortable: true,
        sortDescFirst: true,
        cell: (o) => formatDate(o.order_date ?? ''),
      },
      {
        key: 'ordered_qty',
        header: 'Đặt',
        width: 90,
        align: 'right',
        cell: (o) => <PoQty value={o.ordered_qty} unit={o.unit_name} />,
      },
      {
        key: 'received_qty',
        header: 'Đã nhận',
        width: 90,
        align: 'right',
        cell: (o) => <PoQty value={o.received_qty} unit={o.unit_name} />,
      },
      {
        key: 'remaining_qty',
        header: 'Còn về',
        width: 120,
        sortable: true,
        sortDescFirst: true,
        align: 'right',
        cell: (o) => (
          <span className="flex flex-col items-end tabular-nums">
            <PoQty value={o.remaining_qty} unit={o.unit_name} />
            {remainingInStockUnit(o, unitName) && (
              <span className="text-xs text-muted-foreground">{remainingInStockUnit(o, unitName)}</span>
            )}
            {/*  Một dòng giao nhiều kho: nói phần còn lại đi đâu, để *Đặt* trừ *Đã nhận* không ra số lạ. */}
            {(toNum(o.remaining_elsewhere_qty) ?? 0) > 0 && (
              <span className="text-xs text-muted-foreground">{qtyText(o.remaining_elsewhere_qty)} về kho khác</span>
            )}
          </span>
        ),
      },
      {
        key: 'unit_price',
        header: 'Đơn giá',
        width: 100,
        align: 'right',
        cell: (o) => <MoneyCell value={o.unit_price} />,
      },
      {
        key: 'amount',
        header: 'Thành tiền',
        width: 120,
        align: 'right',
        cell: (o) => <MoneyCell value={o.amount} />,
      },
      {
        key: 'receipts',
        header: 'Phiếu nhập kho',
        width: 140,
        wrap: true,
        cell: (o) =>
          o.receipts?.length ? (
            <DocLinks docs={o.receipts} to={appRoutes.inventory.stockDocDetail} />
          ) : (
            //  Hàng nhận trước khi kho dùng sổ kho thì ĐMH có số nhận mà không có phiếu kho.
            <span className="text-muted-foreground">
              {(toNum(o.received_qty) ?? 0) > 0 ? 'đã nhận, chưa có phiếu kho' : 'chưa nhận'}
            </span>
          ),
      },
      {
        key: 'payment_requests',
        header: 'Đề nghị thanh toán',
        width: 150,
        cell: (o) => (
          <DocLinks docs={o.payment_requests} to={appRoutes.finance.paymentRequestDetail} />
        ),
      },
      {
        key: 'payment_label',
        header: 'Thanh toán',
        width: 130,
        cell: (o) =>
          o.payment_label ? (
            <Badge variant="outline" className="font-normal">
              {o.payment_label}
            </Badge>
          ) : null,
      },
    ],
    [unitName],
  )
  //  Đã hiện một lần thì giữ thẻ trong lúc chờ (đổi cách xếp, bỏ khoảng ngày), không để thẻ biến mất rồi hiện lại.
  const [seen, setSeen] = useState(false)
  if (!seen && data && data.visible !== false && data.total > 0) setSeen(true)
  const hidden = data
    ? data.visible === false || (data.total === 0 && !filtering)
    : !seen && !filtering && !isError
  if (hidden) return null
  return (
    <Card className="mt-3 flex flex-col gap-2 p-4" data-testid="po-card">
      <DataTable
        idColumn={false}
        columns={columns}
        rows={data?.items}
        isLoading={isLoading}
        isError={isError}
        errorMessage={isError ? extractErrorMessage(error) : undefined}
        getRowId={(o) => o.po_item_id ?? o.po_id}
        emptyMessage="Không có đơn mua hàng nào đặt trong khoảng ngày này."
        storageKey="inventory.stock-item.po"
        filtersActive={filtering}
        onResetFilters={() => setPeriod('', '')}
        sortBy={sort ? tableSort.sortBy : ''}
        sortDir={tableSort.sortDir}
        onSortChange={tableSort.handleSortChange}
        pagination={{
          ...COMPACT_PAGINATION,
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'dòng đơn',
        }}
        toolbar={
          <>
            <b className="text-sm">
              {atSite
                ? `Đơn mua hàng có mã này, giao về ${scopeName}`
                : 'Đơn mua hàng có mã này, ở mọi kho'}
            </b>
            <DateRangePicker from={dateFrom} to={dateTo} onChange={setPeriod} placeholder="Ngày đặt..." />
          </>
        }
      />
      <TableLegend>
        Phiếu xuất luôn lấy giá bình quân lúc xuất. Khối này chỉ hiện với người được xem giá.
      </TableLegend>
    </Card>
  )
}
