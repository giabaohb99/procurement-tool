import { useCallback, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { stockReportApi } from '../api/stock-report-api'
import type { StockReportResult } from '../types/stock-report'
import {
  applyReportFilterChanges,
  buildReportFilterParams,
  getFilterDefault,
  isReportFiltering,
  LEDGER_LOT_ID_KEY,
  LEDGER_LOT_NO_KEY,
  LEDGER_REPORT_CODE,
  readLedgerLotId,
  readReportFilterValues,
} from '../utils/stock-report-params'
import { useStockReport, useStockReports } from './use-stock-reports'

/** Báo cáo dài (sổ giao dịch, xuất nhập tồn) nên mặc định 50 dòng một trang (mục 1 tệp 02). */
const REPORT_PAGE_SIZE = 50

export interface StockReportViewOptions {
  /**
   * Tiền tố tên tham số trên đường dẫn (bộ lọc, thứ tự). Trang báo cáo riêng để trống; báo cáo nằm trong một tab của trang
   * khác thì đặt tiền tố riêng để không giẫm tham số của bảng khác cùng trang.
   */
  paramPrefix?: string
  /**
   * Kho cố định (vd tab Sổ giao dịch của màn chi tiết kho): mọi ô lọc loại `warehouse` lấy giá trị này, ẩn khỏi thanh lọc.
   * Kho tổng thì máy chủ tự cộng các kho con.
   */
  fixedWarehouseId?: number
}

/**
 * Trạng thái của một báo cáo kho: bộ ô lọc máy chủ khai, giá trị đang chọn trên đường dẫn, thứ tự, trang, kết quả, xuất
 * Excel. Dùng chung cho trang báo cáo (M5, M6) và tab Sổ giao dịch của màn chi tiết kho; phần bày nằm ở `StockReportTable`.
 */
export function useStockReportView(code: string, { paramPrefix = '', fixedWarehouseId }: StockReportViewOptions = {}) {
  const reports = useStockReports()
  const meta = reports.data?.items.find((item) => item.code === code)
  const allFilters = useMemo(() => meta?.filters ?? [], [meta])
  //  Ô bị cố định không hiện, không đếm vào *đang lọc*, và nút *Xóa lọc* không đụng tới.
  const filters = useMemo(
    () => (fixedWarehouseId ? allFilters.filter((spec) => spec.type !== 'warehouse') : allFilters),
    [allFilters, fixedWarehouseId],
  )

  const [searchParams, setSearchParams] = useSearchParams()
  const values = readReportFilterValues(allFilters, searchParams, paramPrefix)
  if (fixedWarehouseId) {
    for (const spec of allFilters) if (spec.type === 'warehouse') values[spec.key] = String(fixedWarehouseId)
  }
  //  Lô đúng một (KB02, tham số ẩn): gửi kèm cả bản xem lẫn bản xuất Excel.
  const lotId = readLedgerLotId(code, searchParams, paramPrefix)
  const filterParams = {
    ...buildReportFilterParams(allFilters, values),
    ...(lotId ? { [LEDGER_LOT_ID_KEY]: lotId } : {}),
  }
  const filtering = isReportFiltering(filters, values) || lotId !== null

  const changeFilters = useCallback(
    (changes: Record<string, string>) =>
      setSearchParams(
        (current) => {
          const next = applyReportFilterChanges(current, filters, changes, paramPrefix)
          //  Đổi ô Số lô (hay Xóa lọc) thì thôi lọc đúng một lô: ô hiện chữ mới, bộ lọc ẩn không được giữ chữ cũ.
          if (LEDGER_LOT_NO_KEY in changes) next.delete(paramPrefix + LEDGER_LOT_ID_KEY)
          return next
        },
        { replace: true },
      ),
    [filters, paramPrefix, setSearchParams],
  )
  const clearFilters = () => changeFilters(Object.fromEntries(filters.map((spec) => [spec.key, getFilterDefault(spec)])))

  const { sortBy, sortDir, handleSortChange } = useUrlSort(paramPrefix)
  const sortParams: ListParams = sortBy ? { sort_by: sortBy, sort_dir: sortDir } : {}
  const [pageSize, setPageSize] = useState(REPORT_PAGE_SIZE)
  const [page, setPage] = usePageResetOnFilterChange([JSON.stringify(filterParams), sortBy, sortDir])

  //  Ô bắt buộc chưa chọn (KB13 Kho): chưa gọi máy chủ, bảng nhắc chọn thay vì hiện lỗi đỏ 400 (soát báo cáo kho 21/12).
  //  Đọc trên bộ tham số đã dựng: ô có mặc định (khoảng ngày) không gửi vẫn đủ; `0` của ô kho bị bỏ khi dựng nên tính là trống.
  const missingRequired = allFilters.find(
    (spec) => spec.required && (spec.default === undefined || spec.default === null) && !(spec.key in filterParams),
  )
  const report = useStockReport(
    code,
    { ...filterParams, ...sortParams, page, page_size: pageSize },
    { enabled: Boolean(meta) && !missingRequired },
  )
  //  `keepPreviousData` giữ kết quả cũ trong lúc tải trang sau; chỉ dùng khi đúng mã báo cáo đang mở.
  const result: StockReportResult | undefined =
    report.data && (!report.data.code || report.data.code === code) ? report.data : undefined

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
  const isLedger = code === LEDGER_REPORT_CODE
  const title = meta?.title ?? result?.title ?? (isLedger ? 'Sổ giao dịch' : 'Báo cáo kho')
  const activeCount = filters.filter((spec) => (values[spec.key] ?? '') !== getFilterDefault(spec)).length
  const errorMessage = reports.isError
    ? extractErrorMessage(reports.error)
    : unknownReport
      ? `Không có báo cáo mã ${code}, hoặc bạn không được xem báo cáo này.`
      : report.isError
        ? extractErrorMessage(report.error)
        : undefined

  return {
    code,
    meta,
    title,
    filters,
    values,
    filtering,
    activeCount,
    changeFilters,
    clearFilters,
    sortBy,
    sortDir,
    handleSortChange,
    page,
    setPage,
    pageSize,
    setPageSize,
    result,
    isLoading: reports.isLoading || (Boolean(meta) && !missingRequired && report.isLoading),
    hideRows: unknownReport || reports.isError || Boolean(missingRequired),
    /** Nhãn ô bắt buộc còn trống; có thì bảng nhắc chọn, chưa gọi máy chủ, chưa cho xuất Excel. */
    missingRequiredLabel: missingRequired?.label,
    errorMessage,
    exporting,
    exportExcel,
  }
}

export type StockReportView = ReturnType<typeof useStockReportView>
