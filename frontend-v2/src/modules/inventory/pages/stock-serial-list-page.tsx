import { useMemo, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { appConfig } from '@/core/config/app-config'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Badge } from '@/shared/ui/badge'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { SerialHistoryDialog } from '../components/serial-history-dialog'
import { StockReportFilterBar } from '../components/stock-report-filter-bar'
import { SERIAL_STATUS_OPTIONS, serialStatusTone } from '../config/serial-status'
import { useStockSerials } from '../hooks/use-stock-serials'
import type { StockReportFilterSpec } from '../types/stock-report'
import type { StockSerialRow } from '../types/stock-serial'
import { serialLastMove, serialPlace } from '../utils/serial-display'

const ALL = 'all'
/** Dùng lại ô lọc của báo cáo kho: mã hàng tìm tại máy chủ, kho vật lý gồm mọi kho con. */
const STOCK_FILTERS: StockReportFilterSpec[] = [
  { key: 'product_id', label: 'Mã hàng', type: 'product' },
  { key: 'warehouse_id', label: 'Kho', type: 'warehouse' },
]
const FILTER_KEYS = ['status', ...STOCK_FILTERS.map((spec) => spec.key)]

/** Id trên đường dẫn; chữ lạ (link sửa tay) thì bỏ, không gửi máy chủ để khỏi 422. */
const idOf = (value: string) => (/^[1-9]\d{0,17}$/.test(value) ? Number(value) : undefined)

const COLUMNS: DataTableColumn<StockSerialRow>[] = [
  {
    key: 'serial_no',
    header: 'Seri',
    width: 180,
    hideable: false,
    cell: (r) => <span className="font-mono font-medium">{r.serial_no}</span>,
  },
  {
    key: 'product',
    header: 'Mã hàng',
    width: 260,
    wrap: true,
    cell: (r) => (
      <span>
        <span className="font-medium">{r.product_code}</span>
        <span className="block text-xs text-muted-foreground">{r.product_name}</span>
      </span>
    ),
  },
  { key: 'lot_no', header: 'Lô', width: 120, cell: (r) => r.lot_no ?? '' },
  {
    key: 'status',
    header: 'Đang ở',
    width: 260,
    wrap: true,
    cell: (r) => (
      <span className="inline-flex flex-wrap items-center gap-1.5">
        <Badge className={serialStatusTone(r.status)}>{r.status_label}</Badge>
        {serialPlace(r)}
      </span>
    ),
  },
  { key: 'last_move', header: 'Lần đi gần nhất', width: 300, wrap: true, cell: (r) => serialLastMove(r) },
]

/**
 * Màn *Số seri* (bao-CR-810 cụm seri, thiết kế 08 mục 3.6; hợp đồng seri mục 4, 5): gõ đúng số hay đầu số để biết seri đang ở
 * kho nào, đã xuất cho ai. Bấm dòng mở lịch sử (luật D16, không cột Thao tác). Sổ seri ghi theo phiếu có gõ seri: hàng đi bằng
 * phiếu không ghi seri thì sổ không biết, nên màn nói rõ *theo phiếu gần nhất có ghi seri*.
 */
export function StockSerialListPage() {
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [status, setStatus] = useUrlParamState('status', ALL)
  const [productId] = useUrlParamState('product_id', '')
  const [warehouseId] = useUrlParamState('warehouse_id', '')
  const setUrlParams = useSetUrlParams()
  const clearUrlParams = useClearUrlParams()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, status, productId, warehouseId, pageSize])
  const params = useMemo(
    () => ({
      q: debouncedValue.trim() || undefined,
      status: status === ALL ? undefined : Number(status),
      product_id: idOf(productId),
      warehouse_id: idOf(warehouseId),
      page,
      page_size: pageSize,
    }),
    [debouncedValue, status, productId, warehouseId, page, pageSize],
  )
  const { data, isLoading, isError, error } = useStockSerials(params)
  const [opened, setOpened] = useState<StockSerialRow | null>(null)
  const filtering = Boolean(params.q || params.product_id || params.warehouse_id) || status !== ALL
  //  Ô tìm chỉ tìm số seri: gõ mã hàng vào đó ra trống, dễ tưởng mã chưa có seri (A1 thử dev 22/12/2026).
  const noMatch = params.q ? 'Không có seri nào khớp. Muốn tìm theo mã hàng thì chọn ở ô Mã hàng.' : 'Không có seri nào khớp.'
  const emptyMessage = filtering ? noMatch : 'Chưa có seri nào trong sổ.'

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Số seri"
        description="Seri đang ở kho nào, đã xuất cho ai. Theo phiếu gần nhất có ghi seri: hàng đi bằng phiếu không ghi seri thì sổ không biết."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          columns={COLUMNS}
          rows={data?.items}
          getRowId={(r) => r.id}
          isLoading={isLoading}
          isError={isError}
          errorMessage={isError ? extractErrorMessage(error) : undefined}
          emptyMessage={emptyMessage}
          storageKey="inventory.serials"
          onRowClick={setOpened}
          fillHeight
          filtersActive={filtering}
          onResetFilters={() => {
            setKeyword('')
            clearUrlParams(FILTER_KEYS)
          }}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'seri',
          }}
          toolbar={
            <>
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Gõ số seri hoặc đầu số, ví dụ SN-240…"
                placeholderShort="Tìm seri…"
                aria-label="Tìm số seri"
                className="md:max-w-xs md:min-w-64"
              />
              <StockReportFilterBar
                filters={STOCK_FILTERS}
                values={{ product_id: productId, warehouse_id: warehouseId }}
                onChange={setUrlParams}
              />
              <Select value={status} onValueChange={setStatus}>
                <SelectTrigger className="w-full md:w-64" aria-label="Lọc theo trạng thái seri">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {/*  Máy chủ không trả số *Chưa nhập* khi không lọc trạng thái, nên không ghi *Tất cả*. */}
                  <SelectItem value={ALL}>Trạng thái: Trong kho và đã ra</SelectItem>
                  {SERIAL_STATUS_OPTIONS.map((option) => (
                    <SelectItem key={option.value} value={option.value}>
                      Trạng thái: {option.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </>
          }
        />
      </Card>
      {opened && (
        <SerialHistoryDialog key={opened.id} open onOpenChange={(value) => !value && setOpened(null)} serial={opened} />
      )}
    </PageContainer>
  )
}
