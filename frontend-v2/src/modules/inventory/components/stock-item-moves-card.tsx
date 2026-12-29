import { useMemo, useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { COMPACT_PAGE_SIZE, COMPACT_PAGINATION, DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Card } from '@/shared/ui/card'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { SearchField } from '@/shared/ui/search-field'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { useStockItemMoves } from '../hooks/use-stock-matrix'
import type { Num, StockItemMove, StockItemParams } from '../types/stock-matrix'
import { serialRangesText } from '../utils/serial-ranges'
import { qtyText, toNum } from '../utils/stock-matrix'
import { toServerSort } from '../utils/lot-list'
import { MoveSerialsDialog, SerialRangesView } from './stock-item-serial-parts'
import { MoneyCell, TableLegend, TOTAL_CELL_CLASS } from './stock-matrix-cells'

const SORT_KEYS: ReadonlySet<string> = new Set(['date', 'doc_code', 'in_qty', 'out_qty'])

/** Một hàng của bảng: phiếu, hoặc dòng *Tồn đầu kỳ* đứng ngay trước phiếu cũ nhất của kỳ (tài liệu 05 mục 4.5). */
type MoveLine =
  | { kind: 'opening'; date: string; qty: Num; value: Num }
  | { kind: 'move'; move: StockItemMove; index: number }

function signed(value: StockItemMove['in_qty'], sign: '+' | '-') {
  const text = qtyText(value)
  return text ? `${sign}${text}` : ''
}

/**
 * Cột Lý do. Dòng phiếu hủy (L8): chữ máy chủ ghi sẵn *Hủy phiếu <số gốc>*, in nghiêng màu xám để tách khỏi dòng thường; có id
 * phiếu gốc thì chữ đó là liên kết mở phiếu gốc.
 */
function renderReasonCell(m: StockItemMove): ReactNode {
  const text = m.reason ?? ''
  if (!m.is_reversal) return text
  if (m.reverses_doc_id) {
    return (
      <Link
        to={appRoutes.inventory.stockDocDetail(m.reverses_doc_id)}
        className="text-muted-foreground italic hover:text-primary hover:underline"
        title="Mở phiếu gốc"
      >
        {text}
      </Link>
    )
  }
  return <span className="text-muted-foreground italic">{text}</span>
}

/**
 * Bảng *Phiếu kho của mã này*: mới nhất trước, 10 dòng một trang, máy chủ phân trang. Tự gọi API nên đổi trang chỉ tải lại bảng
 * này (plan 261229 mục 5). Đổi kho, công ty, thương hiệu, kỳ, seri hay cỡ trang thì về trang 1.
 */
export function StockItemMovesCard({
  productCode,
  filters,
  atSite,
  scopeName,
  canSeeValue,
  periodFrom = '',
  dateFrom,
  dateTo,
  onDateChange,
  showSerial = false,
  serialInput = '',
  onSerialInputChange,
  serialFilter = '',
}: {
  productCode: string
  /** Bộ lọc đầu trang (kho, công ty, thương hiệu, kỳ), chưa gồm seri và trang. */
  filters: StockItemParams
  atSite: boolean
  scopeName: string
  canSeeValue: boolean
  /** Ngày đầu kỳ, ghi ở dòng *Tồn đầu kỳ*. */
  periodFrom?: string
  dateFrom: string
  dateTo: string
  onDateChange: (from: string, to: string) => void
  /** Mã có seri: cột *Số seri* và ô lọc seri (S5). */
  showSerial?: boolean
  /** Chữ đang gõ ở ô lọc seri (chưa hoãn) và seri đã gửi máy chủ; cùng tham số `serial` với ô seri đầu trang. */
  serialInput?: string
  onSerialInputChange?: (value: string) => void
  serialFilter?: string
}) {
  const tableSort = useUrlSort('moves.')
  const sort = toServerSort(tableSort.sortBy, tableSort.sortDir, SORT_KEYS)
  const oldestFirst = sort === 'date'
  const byDate = !sort || oldestFirst || sort === '-date'
  const params = { ...filters, ...(serialFilter ? { serial: serialFilter } : {}), ...(sort ? { sort } : {}) }
  const [pageSize, setPageSize] = useState<number>(COMPACT_PAGE_SIZE)
  const [page, setPage] = usePageResetOnFilterChange([productCode, params, pageSize])
  const { data, isLoading, isError, error } = useStockItemMoves(productCode, { ...params, page, page_size: pageSize })
  const shown = data?.items.length ?? 0
  const total = data?.total ?? 0
  //  Trang chứa phiếu cũ nhất của kỳ: trang cuối khi mới nhất trước, trang đầu khi cũ trước.
  const atPeriodStart = oldestFirst ? page === 1 : page >= Math.ceil(total / pageSize)
  const lines = useMemo<MoveLine[]>(() => {
    const out: MoveLine[] = (data?.items ?? []).map((move, index) => ({ kind: 'move', move, index }))
    //  Lọc một seri: máy chủ bỏ giới hạn kỳ, không có tồn đầu kỳ (R7). Xếp theo cột khác ngày thì dòng này không có chỗ đứng.
    if (atPeriodStart && byDate && !serialFilter && toNum(data?.opening_qty) !== null) {
      const opening: MoveLine = { kind: 'opening', date: periodFrom, qty: data?.opening_qty, value: data?.opening_value }
      if (oldestFirst) out.unshift(opening)
      else out.push(opening)
    }
    return out
  }, [data, atPeriodStart, byDate, oldestFirst, serialFilter, periodFrom])

  const { can } = usePermission()
  const [serialsOf, setSerialsOf] = useState<StockItemMove | null>(null)
  //  Xem đủ seri một dòng phiếu cần đọc chi tiết phiếu (`stock_doc.read`).
  const canOpenSerials = can('stock_doc', 'read')
  const columns = useMemo(
    () => buildMoveColumns(canSeeValue, showSerial, canOpenSerials ? setSerialsOf : undefined),
    [canSeeValue, showSerial, canOpenSerials],
  )
  const emptyText = serialFilter ? `Không có phiếu nào có seri ${serialFilter}.` : 'Không có phiếu nào trong kỳ này.'

  return (
    <Card className="mt-3 flex flex-col gap-2 p-4">
      <DataTable
        idColumn={false}
        columns={columns}
        rows={lines}
        getRowId={(line) =>
          line.kind === 'opening'
            ? 'opening'
            : `${line.move.id ?? `${line.move.doc_id ?? line.move.doc_code}-${line.index}`}`
        }
        rowClassName={(line) => (line.kind === 'opening' ? 'odd:bg-muted/50 even:bg-muted/50 font-semibold' : undefined)}
        isLoading={isLoading}
        isError={isError}
        errorMessage={isError ? extractErrorMessage(error) : undefined}
        emptyMessage={emptyText}
        storageKey="inventory.stock-item.moves"
        sortBy={sort ? tableSort.sortBy : ''}
        sortDir={tableSort.sortDir}
        onSortChange={tableSort.handleSortChange}
        filtersActive={Boolean(dateFrom || dateTo || serialFilter)}
        onResetFilters={() => {
          onDateChange('', '')
          onSerialInputChange?.('')
        }}
        toolbar={
          <>
            <b className="text-sm">
              {atSite ? `Phiếu kho của mã này tại ${scopeName}` : 'Phiếu kho của mã này ở mọi kho'}
            </b>
            {/* Lọc seri là lịch sử vào ra của một cái, máy chủ bỏ giới hạn kỳ (R7): ô kỳ mờ để khỏi tưởng đang lọc theo kỳ (rà N1). */}
            <span title={serialFilter ? 'Đang lọc theo số seri: xem mọi phiếu có seri này, không theo kỳ' : undefined}>
              <DateRangePicker
                from={dateFrom}
                to={dateTo}
                onChange={onDateChange}
                placeholder="Trong kỳ..."
                disabled={Boolean(serialFilter)}
              />
            </span>
            {showSerial && onSerialInputChange && (
              <SearchField
                value={serialInput}
                onChange={onSerialInputChange}
                placeholder="Lọc theo số seri…"
                placeholderShort="Số seri…"
                aria-label="Lọc phiếu theo số seri"
                className="md:max-w-56"
              />
            )}
          </>
        }
        pagination={{
          ...COMPACT_PAGINATION,
          page,
          pageSize,
          total,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'dòng phiếu',
        }}
      />
      {/* Dòng *Tồn đầu kỳ* luôn có nên bảng không bao giờ rỗng: báo riêng khi kỳ không có phiếu (tài liệu 05 mục 4.5). */}
      {!isLoading && data && shown === 0 && lines.length > 0 && (
        <p className="text-sm text-muted-foreground">{emptyText}</p>
      )}
      {serialsOf?.doc_id && serialsOf.doc_line_id && (
        <MoveSerialsDialog
          docId={serialsOf.doc_id}
          docLineId={serialsOf.doc_line_id}
          docCode={serialsOf.doc_code}
          onClose={() => setSerialsOf(null)}
        />
      )}
      {!byDate && <p className="text-xs text-muted-foreground">Tồn sau tính theo thứ tự ngày.</p>}
      <TableLegend>
        Mỗi dòng là một phiếu đã xác nhận có mã này. Cột Tồn sau và Giá trị tồn sau là của{' '}
        {atSite ? `cả kho ${scopeName}` : 'Kho tổng'}, không gồm ngăn Chờ hủy, Giữ hộ; phiếu ở
        hai ngăn đó ghi <i>không tính vào tồn</i>. Chuyển giữa hai ngăn {atSite ? '' : 'hoặc sang Đang vận chuyển '}ghi <i>nội bộ</i>, không làm đổi tồn. Ô tiền
        để trống khi người xem không được xem tiền của mọi công ty có trong phạm vi đang xem.
      </TableLegend>
    </Card>
  )
}

function buildMoveColumns(
  canSeeValue: boolean,
  showSerial = false,
  onOpenSerials?: (move: StockItemMove) => void,
): DataTableColumn<MoveLine>[] {
  const move = (fn: (m: StockItemMove) => ReactNode) => (line: MoveLine) =>
    line.kind === 'move' ? fn(line.move) : null
  //  Tiền nhập / xuất bằng 0 để trống (dòng nhập không có tiền xuất), như cột số lượng.
  const internal = (m: StockItemMove, value: StockItemMove['in_value'], className: string) =>
    m.internal && qtyText(value) ? (
      <span className="text-muted-foreground">nội bộ</span>
    ) : toNum(value) ? (
      <MoneyCell value={value} className={className} />
    ) : null
  const cols: DataTableColumn<MoveLine>[] = [
    {
      key: 'date',
      header: 'Ngày',
      width: 100,
      sortable: true,
      sortDescFirst: true,
      cell: (line) =>
        line.kind === 'opening' ? (line.date ? formatDate(line.date) : '') : formatDate(line.move.date),
    },
    {
      key: 'doc_code',
      header: 'Số phiếu',
      width: 110,
      hideable: false,
      sortable: true,
      cell: (line) =>
        line.kind === 'opening' ? (
          <span>Tồn đầu kỳ</span>
        ) : line.move.doc_id ? (
          <Link
            to={appRoutes.inventory.stockDocDetail(line.move.doc_id)}
            className="font-semibold text-primary hover:underline"
          >
            {line.move.doc_code}
          </Link>
        ) : (
          line.move.doc_code
        ),
    },
    { key: 'reason', header: 'Lý do', width: 150, wrap: true, cell: move(renderReasonCell) },
    {
      key: 'sub_label',
      header: 'Ngăn',
      width: 180,
      wrap: true,
      cell: move((m) => (
        <>
          {m.sub_label ?? ''}
          {m.counted === false && <span className="block text-xs text-muted-foreground">không tính vào tồn</span>}
        </>
      )),
    },
    //  S5: seri của mã này trên dòng phiếu, dải gọn do máy chủ gộp; bấm mở hộp xem đủ.
    ...(showSerial
      ? [
          {
            key: 'serials',
            header: 'Số seri',
            width: 200,
            wrap: true,
            cell: move((m) => {
              const text = serialRangesText(m.serial_ranges)
              if (!text) return null
              const view = <SerialRangesView value={m.serial_ranges} />
              if (!onOpenSerials || !m.doc_id || !m.doc_line_id) return <span className="font-mono text-xs">{view}</span>
              return (
                <button
                  type="button"
                  className="text-left font-mono text-xs text-primary hover:underline"
                  title="Xem đủ seri của dòng phiếu này"
                  aria-label={text}
                  onClick={() => onOpenSerials(m)}
                >
                  {view}
                </button>
              )
            }),
          },
        ]
      : []),
    {
      key: 'in_qty',
      header: 'Nhập',
      width: 90,
      sortable: true,
      sortDescFirst: true,
      align: 'right',
      cell: move((m) => (
        <span className={cn('tabular-nums', m.counted === false ? 'text-muted-foreground' : 'text-emerald-700 dark:text-emerald-400')}>
          {signed(m.in_qty, '+')}
        </span>
      )),
    },
    {
      key: 'out_qty',
      header: 'Xuất',
      width: 90,
      sortable: true,
      sortDescFirst: true,
      align: 'right',
      cell: move((m) => (
        <span className={cn('tabular-nums', m.counted === false ? 'text-muted-foreground' : 'text-red-700 dark:text-red-400')}>
          {signed(m.out_qty, '-')}
        </span>
      )),
    },
    {
      key: 'balance_qty',
      header: 'Tồn sau',
      width: 100,
      align: 'right',
      hideable: false,
      //  Cột số dư ghi cả số 0 (tồn đầu kỳ 0, xuất hết), khác các cột số lượng khác để trống khi 0.
      cell: (line) => {
        const value = line.kind === 'opening' ? line.qty : line.move.balance_qty
        if (toNum(value) === null) return null
        return <span className={cn('tabular-nums', TOTAL_CELL_CLASS)}>{qtyText(value) || '0'}</span>
      },
    },
  ]
  if (canSeeValue) {
    cols.push(
      {
        key: 'unit_cost',
        header: 'Đơn giá',
        width: 100,
        align: 'right',
        //  Dòng điều chỉnh giá trị (không đổi số lượng, vd phiếu ngầm khi sửa giá ĐMH) không có đơn giá: để trống thay vì ghi 0
        //  (chạy thử giá kho hướng B, G3).
        cell: move((m) => (toNum(m.in_qty) || toNum(m.out_qty) ? <MoneyCell value={m.unit_cost} /> : null)),
      },
      {
        key: 'in_value',
        header: 'Tiền nhập',
        width: 120,
        align: 'right',
        cell: move((m) => internal(m, m.in_value, 'text-emerald-700 dark:text-emerald-400')),
      },
      {
        key: 'out_value',
        header: 'Tiền xuất',
        width: 120,
        align: 'right',
        cell: move((m) => internal(m, m.out_value, 'text-red-700 dark:text-red-400')),
      },
      {
        key: 'balance_value',
        header: 'Giá trị tồn sau',
        width: 130,
        align: 'right',
        cell: (line) => (
          <MoneyCell
            value={line.kind === 'opening' ? line.value : line.move.balance_value}
            className={line.kind === 'opening' ? 'font-bold' : undefined}
          />
        ),
      },
    )
  }
  cols.push({
    key: 'source',
    header: 'Chứng từ gốc',
    width: 150,
    cell: move((m) =>
      m.source_url && m.source_url.startsWith('/') ? (
        <Link to={m.source_url} className="text-primary hover:underline">
          {m.source_label || m.source_url}
        </Link>
      ) : (
        (m.source_label ?? '')
      ),
    ),
  })
  return cols
}

