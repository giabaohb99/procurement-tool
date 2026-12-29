import { Barcode, ClipboardList, Info, MapPin, Pencil } from 'lucide-react'
import { useMemo, useState, type ReactNode } from 'react'
import { Link, useParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { COMPACT_PAGE_SIZE, COMPACT_PAGINATION, DataTable, type DataTableColumn } from '@/shared/data-table'
import { useUrlRangeParam } from '@/shared/hooks/use-url-range-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { FormCard } from '@/shared/ui/form-card'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { ExpiryCell } from '../components/expiry-cell'
import { LotStatusBadge } from '../components/lot-status-badge'
import { serialColumns } from '../components/serial-columns'
import { SerialHistoryDialog } from '../components/serial-history-dialog'
import { StockLotDialog } from '../components/stock-lot-dialog'
import { TOTAL_CELL_CLASS, TOTAL_ROW_CLASS } from '../components/stock-matrix-cells'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useStockLotDetail, useStockLotMoves } from '../hooks/use-stock-lot-list'
import { useStockSerials } from '../hooks/use-stock-serials'
import type { LotBalance, LotDetail, LotMove } from '../types/stock-lot-list'
import type { StockSerialRow } from '../types/stock-serial'
import { daysUntil } from '../utils/lot-expiry'
import { LOT_MOVES_SORT_KEYS, toServerSort } from '../utils/lot-list'

const httpStatus = (error: unknown) => (error as { response?: { status?: number } } | null)?.response?.status

/**
 * Trang một lô (plan `doc/erp/kho/plans/261229-man-lo-hang-dot-1` mục 3.2): năm thẻ xếp dọc, không tab. Nút *Sửa* mở đúng hộp
 * Chi tiết lô của KB05, cùng quyền và luật. Lô ngoài phạm vi máy chủ trả 404, trang ghi không tìm thấy.
 */
export function StockLotDetailPage() {
  const id = Number(useParams().id) || 0
  const { data: lot, isLoading, isError, error } = useStockLotDetail(id)
  const [editing, setEditing] = useState(false)

  if (isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-48 w-full" />
      </PageContainer>
    )
  }
  if (isError || !lot) {
    const missing = !id || httpStatus(error) === 404 || httpStatus(error) === 403
    return (
      <ErrorState
        code={missing ? '404' : undefined}
        title={missing ? 'Không tìm thấy lô' : 'Không tải được lô'}
        description={
          missing
            ? 'Lô không có, hoặc nằm ở kho, công ty bạn không được xem.'
            : 'Máy chủ chưa trả lời. Tải lại trang sau ít phút.'
        }
      >
        <Button asChild variant="outline">
          <Link to={appRoutes.inventory.stockLots}>Về danh sách lô</Link>
        </Button>
      </ErrorState>
    )
  }

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.inventory.stockLots}
        backLabel="Về danh sách lô"
        title={`Lô ${lot.lot_no}`}
        badges={<LotStatusBadge lot={{ qty: lot.qty_total, is_usable: lot.is_usable, days_left: daysUntil(lot.exp_date) }} />}
        actions={[
          lot.can_edit && {
            key: 'edit',
            node: (
              <Button variant="outline" onClick={() => setEditing(true)}>
                <Pencil className="size-4" />
                Sửa
              </Button>
            ),
          },
        ]}
      />
      <div className="space-y-4">
        <LotInfoCard lot={lot} />
        <LotBalancesCard lot={lot} />
        <LotSerialsCard lot={lot} />
        <LotMovesCard lotId={lot.id} />
        <AuditTimeline entity="stock_lot" entityId={lot.id} showMessage dense />
      </div>
      <StockLotDialog lotId={editing ? lot.id : null} onClose={() => setEditing(false)} showPageLink={false} />
    </PageContainer>
  )
}

function Field({ label, children, wide }: { label: string; children: ReactNode; wide?: boolean }) {
  return (
    <div className={wide ? 'space-y-1 sm:col-span-2 lg:col-span-3' : 'space-y-1'}>
      <div className="text-xs text-muted-foreground">{label}</div>
      {children}
    </div>
  )
}

function LotInfoCard({ lot }: { lot: LotDetail }) {
  return (
    <FormCard title="Thông tin lô" icon={Info}>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        <Field label="Số lô">
          <ReadOnlyValue>{lot.lot_no}</ReadOnlyValue>
        </Field>
        <Field label="Mã hàng">
          <ReadOnlyValue>
            <Link to={appRoutes.inventory.stockItem(lot.product_code)} className="font-semibold text-primary hover:underline">
              {lot.product_code}
            </Link>
          </ReadOnlyValue>
        </Field>
        <Field label="Tên hàng">
          <ReadOnlyValue>{lot.product_name}</ReadOnlyValue>
        </Field>
        <Field label="Nơi làm ra">
          <ReadOnlyValue>{lot.supplier_name}</ReadOnlyValue>
        </Field>
        <Field label="Ngày sản xuất">
          <ReadOnlyValue>{formatDate(lot.mfg_date)}</ReadOnlyValue>
        </Field>
        <Field label="Hạn dùng">
          <ReadOnlyValue>
            {lot.exp_date ? <ExpiryCell exp={lot.exp_date} alwaysDays /> : <span className="text-muted-foreground">Chưa ghi hạn</span>}
          </ReadOnlyValue>
        </Field>
        <Field label="Số CAS">
          <ReadOnlyValue>{lot.cas_no ?? ''}</ReadOnlyValue>
        </Field>
        <Field label="Dùng được">
          <ReadOnlyValue>
            {lot.is_usable ? 'Dùng được' : <span className="font-medium text-destructive">Không dùng được</span>}
          </ReadOnlyValue>
        </Field>
        <Field label="Ghi chú Lab" wide>
          <ReadOnlyValue multiline>{lot.lab_note ?? ''}</ReadOnlyValue>
        </Field>
        <Field label="Ghi chú" wide>
          <ReadOnlyValue multiline>{lot.note ?? ''}</ReadOnlyValue>
        </Field>
      </div>
    </FormCard>
  )
}

type BalanceRow =
  | { kind: 'row'; index: number; row: LotBalance }
  | { kind: 'total'; qty: number; serials: number; hasUncounted: boolean }

function LotBalancesCard({ lot }: { lot: LotDetail }) {
  const rows = useMemo<BalanceRow[]>(() => {
    const out: BalanceRow[] = lot.balances.map((row, index) => ({ kind: 'row', index, row }))
    if (lot.balances.length > 0) {
      out.push({
        kind: 'total',
        qty: lot.qty_total,
        serials: lot.balances.reduce((sum, row) => sum + row.serial_count, 0),
        hasUncounted: lot.balances.some((row) => row.counted === false),
      })
    }
    return out
  }, [lot])
  const columns: DataTableColumn<BalanceRow>[] = [
    {
      key: 'site',
      header: 'Kho',
      width: 170,
      wrap: true,
      cell: (r) =>
        r.kind === 'total' ? (
          <span>
            <span className={TOTAL_CELL_CLASS}>Tổng tồn của lô</span>
            {r.hasUncounted && <span className="block text-xs text-muted-foreground">không gồm Chờ hủy, Giữ hộ</span>}
          </span>
        ) : (
          (r.row.site?.name ?? r.row.warehouse.name)
        ),
    },
    {
      key: 'warehouse',
      header: 'Ngăn',
      width: 200,
      wrap: true,
      cell: (r) =>
        r.kind === 'row' ? (
          <span>
            {r.row.warehouse.name}
            {r.row.counted === false && <span className="block text-xs text-muted-foreground">không tính vào tồn</span>}
          </span>
        ) : (
          ''
        ),
    },
    { key: 'condition', header: 'Tình trạng hàng', width: 130, cell: (r) => (r.kind === 'row' ? r.row.condition_label : '') },
    { key: 'brand', header: 'Thương hiệu', width: 120, cell: (r) => (r.kind === 'row' ? (r.row.brand?.name ?? '') : '') },
    { key: 'company', header: 'Công ty', width: 150, wrap: true, cell: (r) => (r.kind === 'row' ? r.row.company.name : '') },
    {
      key: 'qty',
      header: 'Tồn',
      width: 120,
      align: 'right',
      headerAlign: 'right',
      cell: (r) => (
        <span
          className={cn(
            'tabular-nums',
            r.kind === 'total' && TOTAL_CELL_CLASS,
            r.kind === 'row' && r.row.counted === false && 'text-muted-foreground',
          )}
        >
          {formatQuantity(r.kind === 'row' ? r.row.qty : r.qty)}
        </span>
      ),
    },
    {
      key: 'serials',
      header: 'Số seri',
      width: 90,
      align: 'right',
      headerAlign: 'right',
      cell: (r) => {
        const count = r.kind === 'row' ? r.row.serial_count : r.serials
        return count > 0 ? <span className={cn('tabular-nums', r.kind === 'total' && TOTAL_CELL_CLASS)}>{count}</span> : ''
      },
    },
  ]
  return (
    <FormCard title="Đang ở đâu" icon={MapPin}>
      <DataTable
        idColumn={false}
        columns={columns}
        rows={rows}
        getRowId={(r) => (r.kind === 'total' ? 'total' : r.index)}
        //  Dòng Tổng: nền xanh nhạt khai đủ odd / even / hover để sọc của bảng không đè (góp ý chủ dự án 29/12).
        rowClassName={(r) => (r.kind === 'total' ? TOTAL_ROW_CLASS : undefined)}
        emptyMessage="Lô này đã hết hàng ở mọi kho bạn được xem."
        storageKey="inventory.stock-lot.balances"
      />
    </FormCard>
  )
}

function LotSerialsCard({ lot }: { lot: LotDetail }) {
  const { can } = usePermission()
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(COMPACT_PAGE_SIZE)
  const [opened, setOpened] = useState<StockSerialRow | null>(null)
  const { data, isLoading, isError } = useStockSerials({ product_id: lot.product_id, lot_id: lot.id, page, page_size: pageSize })
  const columns = useMemo(
    () => serialColumns({ linkDoc: can('stock_doc', 'read') }).filter((column) => column.key !== 'lot_no'),
    [can],
  )
  //  Dựa vào số seri của lô (gồm cả seri đã ra), không dựa vào dòng tồn: lô xuất hết vẫn còn lịch sử seri (rà Agent 4).
  if (!isLoading && !isError && (data?.total ?? 0) === 0) return null
  return (
    <FormCard title="Số seri của lô" icon={Barcode}>
      <DataTable
        idColumn={false}
        columns={columns}
        rows={data?.items}
        getRowId={(row) => row.id}
        isLoading={isLoading}
        isError={isError}
        emptyMessage="Lô này chưa có số seri nào."
        storageKey="inventory.stock-lot.serials"
        onRowClick={setOpened}
        pagination={{
          ...COMPACT_PAGINATION,
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: (size) => {
            setPageSize(size)
            setPage(1)
          },
          unitLabel: 'seri',
        }}
      />
      {opened && <SerialHistoryDialog open onOpenChange={(open) => !open && setOpened(null)} serial={opened} />}
    </FormCard>
  )
}

function LotMovesCard({ lotId }: { lotId: number }) {
  const { can } = usePermission()
  const canOpenDoc = can('stock_doc', 'read')
  const [pageSize, setPageSize] = useState<number>(COMPACT_PAGE_SIZE)
  //  Sắp xếp và khoảng ngày nằm trên đường dẫn, mỗi bảng một tiền tố (plan 0.3 mục 5.2, 5.3).
  const { sortBy, sortDir, handleSortChange } = useUrlSort('phieu.')
  const [dateFrom, dateTo, setDateRange] = useUrlRangeParam('phieu.from', 'phieu.to')
  const query = {
    ...(toServerSort(sortBy, sortDir, LOT_MOVES_SORT_KEYS) && { sort: toServerSort(sortBy, sortDir, LOT_MOVES_SORT_KEYS) }),
    ...(dateFrom && { date_from: dateFrom }),
    ...(dateTo && { date_to: dateTo }),
  }
  const [page, setPage] = usePageResetOnFilterChange([JSON.stringify(query)])
  const { data, isLoading, isError } = useStockLotMoves(lotId, page, pageSize, query)
  //  Khóa dòng: id dòng sổ khi máy chủ có; chưa có thì theo trang và vị trí, vì phiếu chuyển ra hai dòng cùng `doc_id`.
  const rows = useMemo(
    () => data?.items.map((move, index) => ({ ...move, rowKey: move.id ?? `${data.page}-${index}` })),
    [data],
  )
  //  *Tồn sau* là tồn ngay sau phiếu theo thứ tự thời gian: xếp theo cột khác thì số vẫn giữ, ghi chú dưới bảng.
  const byDate = !LOT_MOVES_SORT_KEYS.has(sortBy) || sortBy === 'doc_date'
  const qty = (value: number) => (value ? <span className="tabular-nums">{formatQuantity(value)}</span> : '')
  const columns: DataTableColumn<LotMove & { rowKey: string | number }>[] = [
    { key: 'doc_date', header: 'Ngày', width: 104, sortable: true, sortDescFirst: true, cell: (r) => formatDate(r.doc_date) },
    {
      key: 'doc_code',
      header: 'Số phiếu',
      width: 150,
      sortable: true,
      cell: (r) =>
        canOpenDoc ? (
          <Link to={appRoutes.inventory.stockDocDetail(r.doc_id)} className="font-semibold text-primary hover:underline">
            {r.doc_code}
          </Link>
        ) : (
          r.doc_code
        ),
    },
    { key: 'reason', header: 'Lý do', width: 160, wrap: true, cell: (r) => r.reason },
    { key: 'qty_in', header: 'Nhập', width: 96, align: 'right', headerAlign: 'right', sortable: true, sortDescFirst: true, cell: (r) => qty(r.qty_in) },
    { key: 'qty_out', header: 'Xuất', width: 96, align: 'right', headerAlign: 'right', sortable: true, sortDescFirst: true, cell: (r) => qty(r.qty_out) },
    {
      key: 'balance_after',
      header: 'Tồn sau của lô',
      width: 130,
      align: 'right',
      headerAlign: 'right',
      cell: (r) => <span className="tabular-nums">{formatQuantity(r.balance_after)}</span>,
    },
    {
      key: 'warehouse',
      header: 'Kho',
      width: 200,
      wrap: true,
      //  Tồn sau không gồm Chờ hủy, Giữ hộ (L-4): dòng ở hai ngăn đó ghi rõ như thẻ Đang ở đâu.
      cell: (r) => (
        <span>
          {r.warehouse.name}
          {r.counted === false && <span className="block text-xs text-muted-foreground">không tính vào tồn</span>}
        </span>
      ),
    },
  ]
  return (
    <FormCard title="Phiếu kho của lô" icon={ClipboardList}>
      <DataTable
        idColumn={false}
        columns={columns}
        rows={rows}
        getRowId={(r) => r.rowKey}
        isLoading={isLoading}
        isError={isError}
        emptyMessage="Lô này chưa có phiếu kho nào bạn được xem."
        storageKey="inventory.stock-lot.moves"
        sortBy={sortBy}
        sortDir={sortDir}
        onSortChange={handleSortChange}
        mobileSort
        filtersActive={Boolean(dateFrom || dateTo)}
        onResetFilters={() => setDateRange('', '')}
        toolbar={<DateRangePicker from={dateFrom} to={dateTo} onChange={setDateRange} placeholder="Ngày phiếu từ… đến…" />}
        pagination={{
          ...COMPACT_PAGINATION,
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: (size) => {
            setPageSize(size)
            setPage(1)
          },
          unitLabel: 'phiếu',
        }}
      />
      {!byDate && (data?.items.length ?? 0) > 0 && (
        <p className="mt-2 text-xs text-muted-foreground">Tồn sau tính theo thứ tự ngày.</p>
      )}
      {/*  L-4: trang có dòng ở ngăn Chờ hủy, Giữ hộ thì nói rõ Tồn sau không gồm hai ngăn đó, như bảng phiếu của mã. */}
      {data?.items.some((move) => move.counted === false) && (
        <p className="mt-1 text-xs text-muted-foreground">Tồn sau không gồm hàng Chờ hủy, Giữ hộ.</p>
      )}
    </FormCard>
  )
}
