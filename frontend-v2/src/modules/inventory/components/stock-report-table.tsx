import { FileDown, Loader2 } from 'lucide-react'
import type { ReactNode } from 'react'
import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { cn } from '@/shared/utils/cn'
import type { StockReportView } from '../hooks/use-stock-report-view'
import type { StockReportColumn, StockReportRow } from '../types/stock-report'
import { estimateHeaderWidth } from '../utils/header-width'
import { formatReportValue, getReportColumnAlign, getReportColumnWidth } from '../utils/stock-report-params'
import { StockReportFilterBar } from './stock-report-filter-bar'

/** Dòng báo cáo không có `id` số nên bọc thêm khóa theo vị trí trong trang. */
interface ReportTableRow {
  key: string
  item: StockReportRow
}

interface StockReportTableProps {
  view: StockReportView
  /** Bảng giãn hết chiều cao khung (trang báo cáo riêng); trong tab thì để bảng cao theo nội dung. */
  fillHeight?: boolean
  /** Nút thêm ở cuối thanh công cụ (vd *Xuất Excel* khi báo cáo nằm trong tab, không có tiêu đề trang để đặt nút). */
  toolbarExtra?: ReactNode
  /**
   * Khóa nhớ bố cục bảng (cột ẩn, ghim, bề rộng) trong `localStorage`. Bảng nằm trong tab truyền khóa riêng để đổi cột ở
   * tab không làm đổi bảng của trang gốc. Bỏ trống =
   * `inventory.report.<mã>`.
   */
  storageKey?: string
  className?: string
  /**
   * Bấm dòng mở chi tiết (luật D16). Chỉ báo cáo có màn chi tiết của dòng mới truyền (KB05 mở chi tiết lô); trả `false` cho dòng
   * không mở được (dòng tồn không lô) để dòng đó không đổi con trỏ.
   */
  onOpenRow?: (item: StockReportRow) => void
  canOpenRow?: (item: StockReportRow) => boolean
}

/**
 * Phần bảng của một báo cáo kho (bao-CR-810, mục 7, 8 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`): ghi chú, bảng,
 * dòng tổng. Máy chủ lái: ô lọc dựng theo `filters` của báo cáo, cột dựng theo `columns` của kết quả. Cột tiền máy chủ tự
 * bỏ với người thiếu `stock_value.read`, giao diện không che thêm. Trạng thái do `useStockReportView` giữ.
 */
export function StockReportTable({
  view,
  fillHeight = false,
  toolbarExtra,
  storageKey,
  className,
  onOpenRow,
  canOpenRow,
}: StockReportTableProps) {
  const { result, filters, values, changeFilters, page } = view
  const { can } = usePermission()
  const canOpenWarehouse = can('warehouse', 'read')
  const rows = useMemo<ReportTableRow[] | undefined>(
    () => result?.items.map((item, index) => ({ key: `${page}-${index}`, item })),
    [result, page],
  )
  const columns = useMemo(
    () => buildReportColumns(result?.columns ?? [], canOpenWarehouse),
    [result?.columns, canOpenWarehouse],
  )

  const filterToolbar =
    filters.length > 0 ? (
      <>
        <div className="hidden md:flex md:flex-wrap md:items-center md:gap-2">
          <StockReportFilterBar filters={filters} values={values} onChange={changeFilters} />
        </div>
        <QuickFilterSheet iconOnly activeCount={view.activeCount} onClearAll={view.clearFilters}>
          <div className="space-y-3">
            <StockReportFilterBar filters={filters} values={values} onChange={changeFilters} />
          </div>
        </QuickFilterSheet>
      </>
    ) : null

  return (
    <Card className={cn('flex flex-col gap-2 p-4 max-md:p-3', fillHeight && 'min-h-0 flex-1', className)}>
      {result?.notes && result.notes.length > 0 && (
        //  Chữ giải thích cách tính gom vào một mục gập sẵn (soát 21/12: ba dòng chữ kỹ thuật trên ô lọc làm rối).
        <details className="group shrink-0 text-xs text-muted-foreground">
          <summary className="w-fit cursor-pointer select-none font-medium text-foreground/80 hover:text-foreground">
            Cách tính
          </summary>
          <ul className="mt-1 list-disc space-y-0.5 pl-4">
            {result.notes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        </details>
      )}
      <DataTable
        fillHeight={fillHeight}
        idColumn={false}
        columns={columns}
        rows={view.hideRows ? [] : rows}
        getRowId={(row) => row.key}
        //  Dòng của phiếu hủy (KB02, KB14 trả `is_reversal`): in nghiêng, chữ nhạt cả dòng (mục 7 tệp 05).
        rowClassName={(row) =>
          cn(
            row.item.is_reversal === true && 'italic text-muted-foreground',
            onOpenRow && (canOpenRow?.(row.item) ?? true) && 'cursor-pointer',
          ) || undefined
        }
        onRowClick={onOpenRow ? (row) => (canOpenRow?.(row.item) ?? true) && onOpenRow(row.item) : undefined}
        isLoading={view.isLoading}
        isError={Boolean(view.errorMessage)}
        errorMessage={view.errorMessage}
        emptyMessage={
          view.missingRequiredLabel
            ? `Chọn ${view.missingRequiredLabel} để xem báo cáo.`
            : view.filtering
              ? 'Không có dòng nào khớp bộ lọc.'
              : 'Báo cáo chưa có dòng nào.'
        }
        storageKey={storageKey ?? `inventory.report.${view.code}`}
        sortBy={view.sortBy}
        sortDir={view.sortDir}
        onSortChange={view.handleSortChange}
        mobileCard={(row: ReportTableRow) => (
          <ReportRowCard columns={result?.columns ?? []} item={row.item} canOpenWarehouse={canOpenWarehouse} />
        )}
        mobileSort
        pagination={{
          page,
          pageSize: view.pageSize,
          total: result?.total ?? 0,
          onPageChange: view.setPage,
          onPageSizeChange: view.setPageSize,
          unitLabel: 'dòng',
        }}
        toolbar={
          filterToolbar || toolbarExtra ? (
            <>
              {filterToolbar}
              {toolbarExtra}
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
  )
}

/** Nút *Xuất Excel* gửi đúng bộ lọc và thứ tự đang xem; người thiếu `stock.export` không thấy nút. */
export function StockReportExportButton({ view }: { view: StockReportView }) {
  const { can } = usePermission()
  if (!can('stock', 'export')) return null
  return (
    <Button
      type="button"
      variant="outline"
      title="Xuất Excel đúng bộ lọc và thứ tự đang xem"
      disabled={view.exporting || !view.meta || Boolean(view.missingRequiredLabel)}
      onClick={() => void view.exportExcel()}
    >
      {view.exporting ? <Loader2 className="size-4 animate-spin" /> : <FileDown className="size-4" />}
      <span className="max-md:sr-only">Xuất Excel</span>
    </Button>
  )
}

/** Cột của bảng theo `columns` máy chủ trả; cột đầu ghim sẵn để cuộn ngang bảng nhiều cột vẫn thấy dòng là gì. */
function buildReportColumns(
  source: readonly StockReportColumn[],
  canOpenWarehouse: boolean,
): DataTableColumn<ReportTableRow>[] {
  return source.map((column, index) => ({
    key: column.key,
    header: column.label,
    width: Math.max(getReportColumnWidth(column.kind), estimateHeaderWidth(column.label, Boolean(column.sortable))),
    align: getReportColumnAlign(column.kind),
    sortable: Boolean(column.sortable),
    wrap: column.kind === 'text' || column.kind === 'breakdown',
    defaultPinned: index === 0,
    hideable: index !== 0,
    cell: (row) => renderReportCell(column, row.item, canOpenWarehouse),
  }))
}

/**
 * Cột tên kho và khóa id KHO VẬT LÝ đi kèm trong dòng (A1 chốt 19/12): bấm tên kho mở kho vật lý, kể cả ngăn Dùng được ẩn, Lỗi,
 * Chờ hủy, Giữ hộ. Dòng không có id (gom theo mã Misa, Kho tổng, kho cũ chưa xếp, máy chủ cũ) in chữ thường, không đoán id theo
 * tên vì kho con trùng tên giữa các kho vật lý.
 */
const WAREHOUSE_ID_KEYS: Readonly<Record<string, string>> = {
  warehouse_name: 'site_id',
  to_warehouse_name: 'to_site_id',
  site_name: 'site_id',
  group_name: 'site_id',
}

/**
 * Liên kết trong ô của bảng báo cáo. `RowLink` mặc định `truncate` (không xuống dòng) mà thẻ `a` là phần tử nội dòng nên chữ dài
 * tràn đè cột bên (soát 21/12: *Hàng đangDEGOđường*). Ô cột chữ dùng liên kết riêng, không `truncate`, để xuống dòng; ô khác thì
 * `block` để `truncate` cắt đúng bằng dấu ba chấm.
 */
function CellLink({ to, wrap, children }: { to: string; wrap: boolean; children: ReactNode }) {
  if (!wrap) {
    return (
      <RowLink to={to} className="block">
        {children}
      </RowLink>
    )
  }
  return (
    <Link
      to={to}
      className="font-medium break-words text-primary hover:underline"
      onClick={(event) => event.stopPropagation()}
      onAuxClick={(event) => event.stopPropagation()}
    >
      {children}
    </Link>
  )
}

function renderReportCell(column: StockReportColumn, item: StockReportRow, canOpenWarehouse: boolean) {
  const raw = item[column.key]
  const wrap = column.kind === 'text' || column.kind === 'breakdown'
  //  Bấm mã hàng mở chi tiết mã; bấm tên kho mở màn kho đó (việc Kho số 6+8, A1 giao 19/12).
  if (column.key === 'product_code' && typeof raw === 'string' && raw.trim()) {
    return (
      <CellLink to={appRoutes.inventory.stockItem(raw.trim())} wrap={wrap}>
        {raw}
      </CellLink>
    )
  }
  const warehouseId = item[WAREHOUSE_ID_KEYS[column.key] ?? '']
  if (canOpenWarehouse && typeof raw === 'string' && raw && typeof warehouseId === 'number' && warehouseId > 0) {
    return (
      <CellLink to={appRoutes.inventory.warehouseDetail(warehouseId)} wrap={wrap}>
        {raw}
      </CellLink>
    )
  }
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
function ReportRowCard({
  columns,
  item,
  canOpenWarehouse,
}: {
  columns: readonly StockReportColumn[]
  item: StockReportRow
  canOpenWarehouse: boolean
}) {
  const [first, ...rest] = columns
  if (!first) return null
  return (
    <div className="space-y-1">
      <div className="font-semibold">{renderReportCell(first, item, canOpenWarehouse)}</div>
      <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-xs">
        {rest.map((column) => {
          const raw = item[column.key]
          const empty = column.kind === 'doc' ? raw === null || raw === undefined || raw === '' : formatReportValue(column.kind, raw) === ''
          if (empty) return null
          return (
            <div key={column.key} className="contents">
              <dt className="text-muted-foreground">{column.label}</dt>
              <dd className="min-w-0 break-words">{renderReportCell(column, item, canOpenWarehouse)}</dd>
            </div>
          )
        })}
      </dl>
    </div>
  )
}
