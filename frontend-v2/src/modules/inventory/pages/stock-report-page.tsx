import { ArrowLeft, FileDown, Loader2 } from 'lucide-react'
import { useCallback, useMemo, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { stockReportApi } from '../api/stock-report-api'
import { StockReportFilterBar } from '../components/stock-report-filter-bar'
import { useStockReport, useStockReports } from '../hooks/use-stock-reports'
import type { StockReportColumn, StockReportResult, StockReportRow } from '../types/stock-report'
import {
  applyReportFilterChanges,
  buildReportFilterParams,
  formatReportValue,
  getFilterDefault,
  getReportColumnAlign,
  getReportColumnWidth,
  isReportFiltering,
  LEDGER_REPORT_CODE,
  readReportFilterValues,
} from '../utils/stock-report-params'

/** Báo cáo dài (sổ giao dịch, xuất nhập tồn) nên mặc định 50 dòng một trang (mục 1 tệp 02). */
const REPORT_PAGE_SIZE = 50

/** Dòng báo cáo không có `id` số nên bọc thêm khóa theo vị trí trong trang. */
interface ReportTableRow {
  key: string
  item: StockReportRow
}

/** M6. Một báo cáo kho theo mã trên đường dẫn `/inventory/reports/:code`. */
export function StockReportPage() {
  //  Mã báo cáo so không phân biệt hoa thường (máy chủ cũng `upper()`): gõ tay `/inventory/reports/kb03` vẫn mở được.
  const code = (useParams().code ?? '').toUpperCase()
  return <StockReportView key={code} code={code} />
}

/** M5. Sổ giao dịch = báo cáo KB02 mở sẵn, có mục menu riêng (mục 2 tệp 05). */
export function StockLedgerPage() {
  return <StockReportView code={LEDGER_REPORT_CODE} />
}

/**
 * Màn chung của báo cáo kho (bao-CR-810, mục 7, 8 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`).
 *
 * Máy chủ lái: ô lọc dựng theo `filters` của báo cáo (từ `GET /api/stock/reports`), cột dựng theo `columns` của kết quả. Lọc,
 * xếp, phân trang tại máy chủ; bộ lọc và thứ tự nằm trên đường dẫn; *Xuất Excel* gửi đúng bộ lọc và thứ tự đang xem.
 * Cột tiền máy chủ tự bỏ với người thiếu `stock_value.read`, giao diện không che thêm.
 */
function StockReportView({ code }: { code: string }) {
  const { can } = usePermission()
  const canExport = can('stock', 'export')
  const isLedger = code === LEDGER_REPORT_CODE

  const reports = useStockReports()
  const meta = reports.data?.items.find((item) => item.code === code)
  const filters = useMemo(() => meta?.filters ?? [], [meta])

  const [searchParams, setSearchParams] = useSearchParams()
  const values = readReportFilterValues(filters, searchParams)
  const filterParams = buildReportFilterParams(filters, values)
  const filtering = isReportFiltering(filters, values)

  const changeFilters = useCallback(
    (changes: Record<string, string>) =>
      setSearchParams((current) => applyReportFilterChanges(current, filters, changes), { replace: true }),
    [filters, setSearchParams],
  )

  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const sortParams: ListParams = sortBy ? { sort_by: sortBy, sort_dir: sortDir } : {}
  const [pageSize, setPageSize] = useState(REPORT_PAGE_SIZE)
  const [page, setPage] = usePageResetOnFilterChange([JSON.stringify(filterParams), sortBy, sortDir])

  const report = useStockReport(code, { ...filterParams, ...sortParams, page, page_size: pageSize }, { enabled: Boolean(meta) })
  //  `keepPreviousData` giữ kết quả cũ trong lúc tải trang sau; chỉ dùng khi đúng mã báo cáo đang mở.
  const result: StockReportResult | undefined =
    report.data && (!report.data.code || report.data.code === code) ? report.data : undefined

  const rows = useMemo<ReportTableRow[] | undefined>(
    () => result?.items.map((item, index) => ({ key: `${page}-${index}`, item })),
    [result, page],
  )
  const columns = useMemo(() => buildReportColumns(result?.columns ?? []), [result?.columns])

  const [exporting, setExporting] = useState(false)
  const once = useSingleFlight()
  const exportExcel = () =>
    once(async () => {
      setExporting(true)
      try {
        await stockReportApi.exportReport(code, { ...filterParams, ...sortParams })
      } catch (error) {
        toast.error(error instanceof Error ? error.message : 'Không xuất được tệp Excel')
      } finally {
        setExporting(false)
      }
    })

  const unknownReport = reports.isSuccess && !meta
  const title = meta?.title ?? result?.title ?? (isLedger ? 'Sổ giao dịch' : 'Báo cáo kho')
  const activeCount = filters.filter((spec) => (values[spec.key] ?? '') !== getFilterDefault(spec)).length
  const errorMessage = reports.isError
    ? extractErrorMessage(reports.error)
    : unknownReport
      ? `Không có báo cáo mã ${code}, hoặc bạn không được xem báo cáo này.`
      : report.isError
        ? extractErrorMessage(report.error)
        : undefined

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title={title}
        description={meta?.description ? <span className="max-md:hidden">{meta.description}</span> : undefined}
        actions={
          <>
            {!isLedger && (
              <Button asChild type="button" variant="outline">
                <Link to={appRoutes.inventory.stockReports}>
                  <ArrowLeft className="size-4" />
                  <span className="max-md:sr-only">Mọi báo cáo</span>
                </Link>
              </Button>
            )}
            {canExport && (
              <Button
                type="button"
                variant="outline"
                title="Xuất Excel đúng bộ lọc và thứ tự đang xem"
                disabled={exporting || !meta}
                onClick={() => void exportExcel()}
              >
                {exporting ? <Loader2 className="size-4 animate-spin" /> : <FileDown className="size-4" />}
                <span className="max-md:sr-only">Xuất Excel</span>
              </Button>
            )}
          </>
        }
      />
      <Card className="flex min-h-0 flex-1 flex-col gap-2 p-4 max-md:p-3">
        {result?.notes && result.notes.length > 0 && (
          <ul className="shrink-0 space-y-0.5 text-xs text-muted-foreground">
            {result.notes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        )}
        <DataTable
          fillHeight
          idColumn={false}
          columns={columns}
          rows={unknownReport || reports.isError ? [] : rows}
          getRowId={(row) => row.key}
          //  Dòng của phiếu hủy (KB02, KB14 trả `is_reversal`): in nghiêng, chữ nhạt cả dòng (mục 7 tệp 05).
          rowClassName={(row) => (row.item.is_reversal === true ? 'italic text-muted-foreground' : undefined)}
          isLoading={reports.isLoading || (Boolean(meta) && report.isLoading)}
          isError={Boolean(errorMessage)}
          errorMessage={errorMessage}
          emptyMessage={filtering ? 'Không có dòng nào khớp bộ lọc.' : 'Báo cáo chưa có dòng nào.'}
          storageKey={`inventory.report.${code}`}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          mobileCard={(row: ReportTableRow) => <ReportRowCard columns={result?.columns ?? []} item={row.item} />}
          mobileSort
          pagination={{
            page,
            pageSize,
            total: result?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'dòng',
          }}
          toolbar={
            filters.length > 0 ? (
              <>
                <div className="hidden md:flex md:flex-wrap md:items-center md:gap-2">
                  <StockReportFilterBar filters={filters} values={values} onChange={changeFilters} />
                </div>
                <QuickFilterSheet
                  iconOnly
                  activeCount={activeCount}
                  onClearAll={() => changeFilters(Object.fromEntries(filters.map((spec) => [spec.key, getFilterDefault(spec)])))}
                >
                  <div className="space-y-3">
                    <StockReportFilterBar filters={filters} values={values} onChange={changeFilters} />
                  </div>
                </QuickFilterSheet>
              </>
            ) : undefined
          }
        />
        {result?.summary && result.summary.items.length > 0 && (
          <section aria-label={result.summary.label} className="shrink-0 border-t pt-2 text-sm">
            <h2 className="mb-1 font-semibold">{result.summary.label}</h2>
            <dl className="flex flex-wrap gap-x-6 gap-y-1">
              {result.summary.items.map((item) => (
                <div key={item.label} className="flex gap-2">
                  <dt className="text-muted-foreground">{item.label}</dt>
                  <dd className="font-semibold tabular-nums">{formatReportValue(item.kind, item.value)}</dd>
                </div>
              ))}
            </dl>
          </section>
        )}
      </Card>
    </PageContainer>
  )
}

/** Cột của bảng theo `columns` máy chủ trả; cột đầu ghim sẵn để cuộn ngang bảng nhiều cột vẫn thấy dòng là gì. */
function buildReportColumns(source: readonly StockReportColumn[]): DataTableColumn<ReportTableRow>[] {
  return source.map((column, index) => ({
    key: column.key,
    header: column.label,
    width: getReportColumnWidth(column.kind),
    align: getReportColumnAlign(column.kind),
    sortable: Boolean(column.sortable),
    wrap: column.kind === 'text' || column.kind === 'breakdown',
    defaultPinned: index === 0,
    hideable: index !== 0,
    cell: (row) => renderReportCell(column, row.item),
  }))
}

function renderReportCell(column: StockReportColumn, item: StockReportRow) {
  const raw = item[column.key]
  if (column.kind === 'doc') {
    const docNo = raw === null || raw === undefined ? '' : String(raw)
    const docId = item.doc_id
    if (docNo && typeof docId === 'number' && docId > 0) {
      return <RowLink to={appRoutes.inventory.stockDocDetail(docId)}>{docNo}</RowLink>
    }
    return docNo
  }
  const text = formatReportValue(column.kind, raw)
  if (column.kind === 'qty' || column.kind === 'money' || column.kind === 'price') {
    return <span className="tabular-nums">{text}</span>
  }
  return text
}

/**
 * Thẻ của một dòng trên điện thoại: cột đầu làm tiêu đề, các cột còn lại thành cặp nhãn: giá trị, bỏ ô trống cho thẻ gọn.
 * Bảng báo cáo nhiều cột, cuộn ngang trên màn hẹp thì mỗi dòng cao gấp mấy lần vì cột chữ xuống dòng.
 */
function ReportRowCard({ columns, item }: { columns: readonly StockReportColumn[]; item: StockReportRow }) {
  const [first, ...rest] = columns
  if (!first) return null
  return (
    <div className="space-y-1">
      <div className="font-semibold">{renderReportCell(first, item)}</div>
      <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-xs">
        {rest.map((column) => {
          const raw = item[column.key]
          const empty = column.kind === 'doc' ? raw === null || raw === undefined || raw === '' : formatReportValue(column.kind, raw) === ''
          if (empty) return null
          return (
            <div key={column.key} className="contents">
              <dt className="text-muted-foreground">{column.label}</dt>
              <dd className="min-w-0 break-words">{renderReportCell(column, item)}</dd>
            </div>
          )
        })}
      </dl>
    </div>
  )
}
