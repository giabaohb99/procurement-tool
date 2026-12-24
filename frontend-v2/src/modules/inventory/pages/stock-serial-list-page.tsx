import { useMemo, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { appConfig } from '@/core/config/app-config'
import { DataTable } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { SerialHistoryDialog } from '../components/serial-history-dialog'
import { SERIAL_STATUS_ALL, serialColumns } from '../components/serial-columns'
import { SerialStatusSelect } from '../components/serial-status-select'
import { StockReportFilterBar } from '../components/stock-report-filter-bar'
import { useStockSerials } from '../hooks/use-stock-serials'
import type { StockReportFilterSpec } from '../types/stock-report'
import type { StockSerialRow } from '../types/stock-serial'

const ALL = SERIAL_STATUS_ALL
/** Dùng lại ô lọc của báo cáo kho: mã hàng tìm tại máy chủ, kho vật lý gồm mọi kho con. */
const STOCK_FILTERS: StockReportFilterSpec[] = [
  { key: 'product_id', label: 'Mã hàng', type: 'product' },
  { key: 'warehouse_id', label: 'Kho', type: 'warehouse' },
]
const FILTER_KEYS = ['status', ...STOCK_FILTERS.map((spec) => spec.key)]

/** Id trên đường dẫn; chữ lạ (link sửa tay) thì bỏ, không gửi máy chủ để khỏi 422. */
const idOf = (value: string) => (/^[1-9]\d{0,17}$/.test(value) ? Number(value) : undefined)

/** Cột dùng chung với khối seri ở chi tiết mã (plan 261223 S4). */
const COLUMNS = serialColumns()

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
              <SerialStatusSelect value={status} onChange={setStatus} />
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
