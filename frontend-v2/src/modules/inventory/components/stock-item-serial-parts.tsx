import { X } from 'lucide-react'
import { useMemo, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { COMPACT_PAGE_SIZE, COMPACT_PAGINATION, DataTable } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { SearchField } from '@/shared/ui/search-field'
import { useStockSerials } from '../hooks/use-stock-serials'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { useStockDoc } from '../hooks/use-stock-docs'
import type { SerialRanges } from '../types/stock-matrix'
import type { StockSerialListParams, StockSerialRow } from '../types/stock-serial'
import { toServerSort } from '../utils/lot-list'
import { SERIAL_STATUS_ALL, serialColumns } from './serial-columns'
import { SerialHistoryDialog } from './serial-history-dialog'
import { SerialStatusSelect } from './serial-status-select'

/**
 * Dải gọn của S3, S5: mỗi số seri là một khối không ngắt, chỉ xuống dòng ở khoảng trắng quanh mũi tên và dấu phẩy. Ngắt tự do thì
 * cột hẹp tách *DEMO-* khỏi *IT004* ngay ở dấu gạch nối (soát dev b99b1dfe0).
 */
export function SerialRangesView({ value, className }: { value: SerialRanges | null | undefined; className?: string }) {
  const ranges = (value?.ranges ?? []).filter(Boolean)
  const more = value?.more ?? 0
  if (ranges.length === 0 && !more) return null
  return (
    <span className={className}>
      {ranges.map((range, i) => (
        <span key={`${range}-${i}`}>
          {i > 0 && ', '}
          {range.split(' → ').map((part, j) => (
            <span key={j}>
              {j > 0 && ' → '}
              <span className="whitespace-nowrap">{part}</span>
            </span>
          ))}
        </span>
      ))}
      {more > 0 && <span className="whitespace-nowrap">{ranges.length ? ` và ${more} seri khác` : `${more} seri`}</span>}
    </span>
  )
}

/** S1: ô ghi số seri đang xem ở đầu trang, nút x bỏ (xóa `serial`, giữ thương hiệu). */
export function SerialChip({ serial, onClear }: { serial: string; onClear: () => void }) {
  return (
    <span
      className="inline-flex h-9 items-center gap-1 rounded-md border border-primary/40 bg-primary/5 pl-2.5 pr-1 text-xs"
      data-testid="serial-chip"
    >
      Seri <b className="font-mono">{serial}</b>
      <button
        type="button"
        aria-label="Bỏ seri"
        className="rounded-sm p-1 text-muted-foreground hover:text-foreground"
        onClick={onClear}
      >
        <X className="size-3.5" />
      </button>
    </span>
  )
}

/** Số dòng hỏi một lần khi tìm đúng một seri để ghim lên đầu. */
const PIN_LOOKUP_SIZE = 20
const SERIAL_SORT_KEYS: ReadonlySet<string> = new Set(['serial_no', 'lot_no', 'last_date'])
const sameSerial = (a: string, b: string) => a.trim().toLocaleLowerCase('vi') === b.trim().toLocaleLowerCase('vi')

interface StockItemSerialsCardProps {
  productId: number
  /** Kho vật lý đang xem; vắng là Kho tổng. Lọc theo kho thì seri đã ra (không còn kho) rơi ra ngoài (R5). */
  siteId?: number
  companyId?: number
  /** 0 = chưa có thương hiệu. */
  brandId?: number
  /** Seri đang xem (`serial` trên đường dẫn): dòng đó lên đầu, có viền. */
  serial: string
}

/**
 * S4: khối *Số seri của mã này* ở chi tiết mã (plan 261223 mục 4, mục 5). Dùng lại cột, ô trạng thái và hộp lịch sử của màn Số
 * seri; bỏ cột Mã hàng. Lọc theo đúng ô Kho, Công ty, Thương hiệu đầu trang (gửi máy chủ, phân trang ở máy chủ), thêm ô tìm seri
 * (đúng số hoặc đầu chuỗi) và ô trạng thái. Seri đang xem gọi riêng một lần không lọc kho, ghép lên đầu trang 1.
 */
export function StockItemSerialsCard({ productId, siteId, companyId, brandId, serial }: StockItemSerialsCardProps) {
  const { can } = usePermission()
  const [keyword, setKeyword] = useState('')
  const q = useDebouncedValue(keyword, 350).trim()
  const [status, setStatus] = useState(SERIAL_STATUS_ALL)
  const [pageSize, setPageSize] = useState<number>(COMPACT_PAGE_SIZE)
  //  R5: đang xem một kho thì chỉ còn seri Trong kho.
  const inStockOnly = Boolean(siteId)
  const statusParam = inStockOnly ? 1 : status === SERIAL_STATUS_ALL ? undefined : Number(status)
  //  Khoảng ngày của lần đi gần nhất, nằm trên đường dẫn; tên riêng để không lẫn với kỳ của trang (`date_from`).
  const [dateFrom] = useUrlParamState('serial_from', '')
  const [dateTo] = useUrlParamState('serial_to', '')
  const setUrlParams = useSetUrlParams()
  const setPeriod = (from: string, to: string) => setUrlParams({ serial_from: from || null, serial_to: to || null })
  const tableSort = useUrlSort('serials.')
  const sort = toServerSort(tableSort.sortBy, tableSort.sortDir, SERIAL_SORT_KEYS)
  const [page, setPage] = usePageResetOnFilterChange([
    productId, siteId, companyId, brandId, q, statusParam, dateFrom, dateTo, sort, pageSize,
  ])
  const params = useMemo<StockSerialListParams>(
    () => ({
      product_id: productId,
      ...(siteId ? { warehouse_id: siteId } : {}),
      ...(companyId !== undefined ? { company_id: companyId } : {}),
      ...(brandId !== undefined ? { brand_id: brandId } : {}),
      ...(q ? { q } : {}),
      ...(statusParam !== undefined ? { status: statusParam } : {}),
      ...(dateFrom ? { date_from: dateFrom } : {}),
      ...(dateTo ? { date_to: dateTo } : {}),
      ...(sort ? { sort } : {}),
      page,
      page_size: pageSize,
    }),
    [productId, siteId, companyId, brandId, q, statusParam, dateFrom, dateTo, sort, page, pageSize],
  )
  const { data, isLoading, isError, error } = useStockSerials(params)
  //  Seri đang xem: không lọc kho (seri đã ra vẫn lên đầu), giữ thương hiệu đầu trang.
  const pinQuery = useStockSerials(
    { q: serial, product_id: productId, ...(brandId !== undefined ? { brand_id: brandId } : {}), page_size: PIN_LOOKUP_SIZE },
    Boolean(serial),
  )
  const pinned = serial ? ((pinQuery.data?.items ?? []).find((r) => sameSerial(r.serial_no, serial)) ?? null) : null
  const rows = useMemo(() => {
    const list = data?.items ?? []
    if (!pinned || page !== 1) return list
    return [pinned, ...list.filter((r) => r.id !== pinned.id)]
  }, [data, pinned, page])
  const [opened, setOpened] = useState<StockSerialRow | null>(null)
  const columns = useMemo(() => serialColumns({ linkDoc: can('stock_doc', 'read') }), [can])
  const filtering = Boolean(q || dateFrom || dateTo) || (!inStockOnly && status !== SERIAL_STATUS_ALL)

  return (
    <Card className="mt-3 flex flex-col gap-2 p-4" data-testid="item-serials">
      <DataTable
        idColumn={false}
        columns={columns}
        rows={rows}
        getRowId={(r) => r.id}
        rowClassName={(r) => (pinned && r.id === pinned.id ? 'odd:bg-row-selected even:bg-row-selected ring-1 ring-inset ring-primary' : undefined)}
        isLoading={isLoading}
        isError={isError}
        errorMessage={isError ? extractErrorMessage(error) : undefined}
        emptyMessage={filtering ? 'Không có seri nào khớp.' : 'Chưa có seri nào trong phạm vi đang xem.'}
        storageKey="inventory.stock-item.serials"
        onRowClick={setOpened}
        filtersActive={filtering}
        onResetFilters={() => {
          setKeyword('')
          setStatus(SERIAL_STATUS_ALL)
          setPeriod('', '')
        }}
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
          unitLabel: 'seri',
        }}
        toolbar={
          <>
            <b className="text-sm">Số seri của mã này</b>
            <SearchField
              value={keyword}
              onChange={setKeyword}
              placeholder="Gõ số seri hoặc đầu số…"
              placeholderShort="Tìm seri…"
              aria-label="Tìm số seri của mã này"
              className="md:max-w-xs md:min-w-56"
            />
            <SerialStatusSelect value={status} onChange={setStatus} inStockOnly={inStockOnly} className="w-full md:w-60" />
            <DateRangePicker from={dateFrom} to={dateTo} onChange={setPeriod} placeholder="Lần đi gần nhất..." />
          </>
        }
      />
      {opened && (
        <SerialHistoryDialog key={opened.id} open onOpenChange={(value) => !value && setOpened(null)} serial={opened} />
      )}
    </Card>
  )
}

interface MoveSerialsDialogProps {
  docId: number
  docLineId: number
  docCode: string
  onClose: () => void
}

/**
 * S5: bảng Phiếu kho chỉ ghi dải gọn (*IT001 → IT010 và 5 seri khác*); bấm thì hộp này đọc chi tiết phiếu, lấy đủ seri của đúng
 * dòng phiếu (`doc_line_id`). Cần `stock_doc.read`.
 */
export function MoveSerialsDialog({ docId, docLineId, docCode, onClose }: MoveSerialsDialogProps) {
  const { data, isLoading, isError, error } = useStockDoc(docId)
  const serials = data?.lines?.find((line) => line.id === docLineId)?.serial_nos ?? []
  return (
    <Dialog open onOpenChange={(value) => !value && onClose()}>
      <DialogContent closeLabel="Đóng" className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Số seri trên phiếu {docCode}</DialogTitle>
          <DialogDescription>Seri của mã này trên dòng phiếu, theo thứ tự đã ghi.</DialogDescription>
        </DialogHeader>
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Đang tải…</p>
        ) : isError ? (
          <p className="text-sm text-destructive">Không tải được phiếu: {extractErrorMessage(error)}</p>
        ) : serials.length === 0 ? (
          <p className="text-sm text-muted-foreground">Dòng phiếu này không có seri.</p>
        ) : (
          <div className="max-h-80 overflow-y-auto rounded-md border p-2">
            <p className="mb-1 text-xs text-muted-foreground">{serials.length} seri</p>
            <ul className="grid grid-cols-2 gap-x-4 gap-y-0.5 font-mono text-xs sm:grid-cols-3">
              {serials.map((no) => (
                <li key={no}>{no}</li>
              ))}
            </ul>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
