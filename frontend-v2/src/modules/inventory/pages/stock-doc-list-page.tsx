import { ChevronDown, Plus, Trash2 } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { useAuthStore } from '@/core/auth/auth-store'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_DOC_STATUS, STOCK_DOC_STATUS_CODE, STOCK_DOC_TYPE } from '@/shared/constants/statuses'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { useClearUrlParams, useSetUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/shared/ui/dropdown-menu'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { StockDocStatusBadge } from '../components/stock-doc-status-badge'
import {
  useStockCompanies,
  useStockReasons,
  useStockWarehouses,
  useSupplierById,
  useSupplierSearch,
  useUserSearch,
} from '../hooks/use-stock-catalog'
import { useStockDocMutations, useStockDocs } from '../hooks/use-stock-docs'
import type { StockDoc } from '../types/stock-doc'
import { buildStockDocListParams, OPEN_STATUSES, STATUS_ALL } from '../utils/stock-doc-list-params'
import { displayDocNo, reversalLabel, toNumber } from '../utils/stock-doc-form'

/** Mốc "tất cả" của ô chọn id: KHÔNG dùng `0` (id 0 là giá trị thật — bẫy bảng có bộ lọc, duoc-CR-322). */
const ALL = 'all'

/**
 * M1. Danh sách phiếu kho (bao-CR-810, mục 4 tệp `doc/erp/kho/tai-lieu-ky-thuat/05-man-hinh.md`).
 *
 * Lọc, xếp, phân trang tại máy chủ; mọi bộ lọc nằm trên đường dẫn. Mặc định chỉ hiện phiếu nháp và đã xác nhận (phiếu đã
 * hủy chọn riêng ở ô trạng thái). Chưa làm: nút *Lập phiếu nhập từ đơn mua hàng* (M3), *In*, *Xuất Excel*.
 */
export function StockDocListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canCreate = can('stock_doc', 'create')
  const canDelete = can('stock_doc', 'delete')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [docType, setDocType] = useUrlParamState('doc_type', ALL)
  const [status, setStatus] = useUrlParamState('status', OPEN_STATUSES)
  const [reasonId, setReasonId] = useUrlParamState('reason_id', ALL)
  const [warehouseId, setWarehouseId] = useUrlParamState('warehouse_id', ALL)
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [partnerId, setPartnerId] = useUrlParamState('partner_id', ALL)
  const [createdBy, setCreatedBy] = useUrlParamState('created_by', ALL)
  const [dateFrom] = useUrlParamState('date_from', '')
  const [dateTo] = useUrlParamState('date_to', '')
  const setUrlParams = useSetUrlParams()
  const clearUrlParams = useClearUrlParams()
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { data: reasons } = useStockReasons(docType === ALL ? undefined : Number(docType))
  const { data: warehouses } = useStockWarehouses({ enabled: can('warehouse', 'read') })
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })

  const filters = {
    docType,
    status,
    reasonId,
    warehouseId,
    companyId,
    partnerId,
    createdBy,
    dateFrom,
    dateTo,
    q: debouncedValue,
  }
  const [page, setPage] = usePageResetOnFilterChange([filters, sortBy, sortDir])
  const params: ListParams = {
    ...buildStockDocListParams(filters, ALL),
    page,
    page_size: pageSize,
    ...(sortBy ? { sort_by: sortBy, sort_dir: sortDir } : {}),
  }
  const { data, isLoading, isError } = useStockDocs(params)
  const { remove } = useStockDocMutations()

  const filtering =
    Boolean(debouncedValue) ||
    [docType, reasonId, warehouseId, companyId, partnerId, createdBy].some((v) => v !== ALL) ||
    status !== OPEN_STATUSES ||
    Boolean(dateFrom || dateTo)

  //  Chặn bấm đúp bằng ref (đổi ngay trong tick), `disabled` chỉ để báo hiệu — bẫy biểu mẫu thứ tư.
  const deletingRef = useRef(false)
  const columns = useMemo<DataTableColumn<StockDoc>[]>(() => {
    const handleDelete = async (doc: StockDoc) => {
      if (deletingRef.current) return
      const ok = await confirm({
        title: 'Xóa phiếu nháp',
        message: `Xóa hẳn phiếu nháp ${displayDocNo(doc)}? Phiếu nháp chưa đổi tồn nên xóa không ảnh hưởng số tồn.`,
        confirmLabel: 'Xóa phiếu',
      })
      if (!ok) return
      deletingRef.current = true
      try {
        await remove.mutateAsync(doc.id)
        toast.success('Đã xóa phiếu nháp')
      } catch {
        //  Toast lỗi chung của `httpClient` đã báo (vd phiếu vừa được người khác xác nhận).
      } finally {
        deletingRef.current = false
      }
    }
    return [
      {
        key: 'doc_no',
        header: 'Số phiếu',
        width: 190,
        hideable: false,
        defaultPinned: true,
        cell: (doc) => (
          <div className="min-w-0">
            <RowLink to={appRoutes.inventory.stockDocDetail(doc.id)} className="block tabular-nums">
              {displayDocNo(doc)}
            </RowLink>
            {doc.reverses_doc_id ? (
              <Link
                to={appRoutes.inventory.stockDocDetail(doc.reverses_doc_id)}
                className="block truncate text-xs text-muted-foreground italic hover:text-primary hover:underline"
                onClick={(event) => event.stopPropagation()}
              >
                {reversalLabel(doc)}
              </Link>
            ) : !doc.doc_no ? (
              <div className="text-xs text-muted-foreground">Số tạm</div>
            ) : null}
          </div>
        ),
      },
      {
        key: 'doc_date',
        header: 'Ngày',
        width: 110,
        sortable: true,
        sortDescFirst: true,
        cell: (doc) => <span className="tabular-nums">{formatDate(doc.doc_date)}</span>,
      },
      { key: 'doc_type', header: 'Loại phiếu', width: 130, sortable: true, cell: (doc) => doc.doc_type_label ?? '' },
      { key: 'reason_name', header: 'Loại nhập xuất', width: 190, wrap: true, cell: (doc) => doc.reason_name ?? '' },
      {
        key: 'warehouse_name',
        header: 'Kho',
        width: 220,
        wrap: true,
        cell: (doc) => (
          <span>
            {doc.warehouse_name}
            {doc.to_warehouse_name && <span className="text-muted-foreground"> sang {doc.to_warehouse_name}</span>}
          </span>
        ),
      },
      { key: 'company_name', header: 'Công ty', width: 200, wrap: true, cell: (doc) => doc.company_name ?? '' },
      { key: 'partner_name', header: 'Nhà cung cấp, nơi gia công', width: 200, wrap: true, cell: (doc) => doc.partner_name ?? '' },
      {
        key: 'line_count',
        header: 'Số dòng',
        width: 80,
        align: 'right',
        cell: (doc) => <span className="tabular-nums">{doc.line_count ?? 0}</span>,
      },
      {
        //  Không tự che theo quyền: máy chủ trả `null` ở phiếu người xem không được xem giá.
        key: 'total_amount',
        header: 'Tổng tiền',
        width: 130,
        align: 'right',
        cell: (doc) =>
          toNumber(doc.total_amount) !== null ? (
            <span className="tabular-nums">{formatMoney(doc.total_amount)}</span>
          ) : (
            ''
          ),
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 150,
        sortable: true,
        cell: (doc) => (
          <div className="flex min-w-0 flex-col items-start gap-0.5">
            <StockDocStatusBadge status={doc.status} label={doc.status_label} />
            {doc.status === STOCK_DOC_STATUS_CODE.CANCELLED && doc.reversed_by_doc_id ? (
              <Link
                to={appRoutes.inventory.stockDocDetail(doc.reversed_by_doc_id)}
                className="text-xs text-primary hover:underline"
                onClick={(event) => event.stopPropagation()}
              >
                Phiếu hủy {doc.reversed_by_doc_no ?? ''}
              </Link>
            ) : null}
          </div>
        ),
      },
      { key: 'source_code', header: 'Chứng từ gốc', width: 140, cell: (doc) => doc.source_code ?? '' },
      {
        key: 'created_by_name',
        header: 'Người lập',
        width: 150,
        cell: (doc) => doc.created_by_name ?? '',
      },
      {
        key: 'posted_by_name',
        header: 'Người xác nhận',
        width: 150,
        cell: (doc) => doc.posted_by_name ?? '',
      },
      {
        key: 'actions',
        header: 'Thao tác',
        width: 80,
        align: 'center',
        hideable: false,
        cell: (doc) =>
          canDelete && doc.status === STOCK_DOC_STATUS_CODE.DRAFT && !doc.is_auto ? (
            <Button
              type="button"
              variant="ghost"
              size="icon"
              aria-label={`Xóa phiếu nháp ${displayDocNo(doc)}`}
              title="Xóa phiếu nháp"
              onClick={(event) => {
                event.stopPropagation()
                void handleDelete(doc)
              }}
            >
              <Trash2 className="size-4 text-destructive" />
            </Button>
          ) : null,
      },
    ]
  }, [canDelete, remove])

  const selectClass = 'w-full md:w-44 h-9 text-xs'
  const filterControls = (
    <>
      <Select value={docType} onValueChange={setDocType}>
        <SelectTrigger className={selectClass} aria-label="Loại phiếu">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Mọi loại phiếu</SelectItem>
          {STOCK_DOC_TYPE.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select value={status} onValueChange={setStatus}>
        <SelectTrigger className={selectClass} aria-label="Trạng thái">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={OPEN_STATUSES}>Nháp và đã xác nhận</SelectItem>
          <SelectItem value={STATUS_ALL}>Mọi trạng thái</SelectItem>
          {STOCK_DOC_STATUS.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      <Select value={reasonId} onValueChange={setReasonId}>
        <SelectTrigger className={selectClass} aria-label="Loại nhập xuất">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Mọi loại nhập xuất</SelectItem>
          {(reasons?.items ?? []).map((reason) => (
            <SelectItem key={reason.id} value={String(reason.id)}>
              {reason.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {can('warehouse', 'read') && (
        <Select value={warehouseId} onValueChange={setWarehouseId}>
          <SelectTrigger className={selectClass} aria-label="Kho">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Mọi kho</SelectItem>
            {(warehouses?.items ?? [])
              //  Kho tổng không có phiếu (máy chủ lọc đúng kho, không cộng kho con) nên không đưa vào ô lọc.
              .filter((w) => w.uses_stock_ledger && !w.is_group)
              .map((w) => (
                <SelectItem key={w.id} value={String(w.id)}>
                  {w.name}
                </SelectItem>
              ))}
          </SelectContent>
        </Select>
      )}

      {can('company', 'read') && (
        <Select value={companyId} onValueChange={setCompanyId}>
          <SelectTrigger className={selectClass} aria-label="Công ty">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Mọi công ty</SelectItem>
            {(companies?.items ?? []).map((c) => (
              <SelectItem key={c.id} value={String(c.id)}>
                {c.short_name || c.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}

      <PartnerFilter value={partnerId} allValue={ALL} onChange={setPartnerId} />
      <CreatorFilter value={createdBy} allValue={ALL} onChange={setCreatedBy} />

      <DateRangePicker
        from={dateFrom}
        to={dateTo}
        placeholder="Ngày phiếu..."
        className="w-full md:w-auto"
        //  Một lượt ghi URL cho cả hai đầu — gọi hai setter liền nhau thì lần sau đè mất lần trước.
        onChange={(from, to) => setUrlParams({ date_from: from || null, date_to: to || null })}
      />
    </>
  )

  const activeCount = [
    docType !== ALL,
    status !== OPEN_STATUSES,
    reasonId !== ALL,
    warehouseId !== ALL,
    companyId !== ALL,
    partnerId !== ALL,
    createdBy !== ALL,
    Boolean(dateFrom || dateTo),
  ].filter(Boolean).length

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Phiếu kho"
        description={
          <span className="max-md:hidden">Phiếu nhập, xuất, chuyển, điều chỉnh của sổ kho sản xuất.</span>
        }
        actions={
          canCreate ? (
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button className="max-md:flex-1">
                  <Plus className="size-4" />
                  Tạo phiếu
                  <ChevronDown className="size-4" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                {STOCK_DOC_TYPE.map((option) => (
                  <DropdownMenuItem
                    key={option.value}
                    onSelect={() => navigate(appRoutes.inventory.stockDocNew(Number(option.value)))}
                  >
                    {option.label}
                  </DropdownMenuItem>
                ))}
              </DropdownMenuContent>
            </DropdownMenu>
          ) : undefined
        }
      />

      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(doc) => doc.id}
          onRowClick={(doc) => navigate(appRoutes.inventory.stockDocDetail(doc.id))}
          getRowHref={(doc) => appRoutes.inventory.stockDocDetail(doc.id)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={filtering ? 'Không có phiếu kho nào khớp bộ lọc.' : 'Chưa có phiếu kho nào.'}
          storageKey="inventory.stock-docs"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          mobileCard={(doc: StockDoc) => <StockDocCard doc={doc} />}
          mobileSort
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'phiếu',
          }}
          toolbar={
            <>
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm số phiếu, số hóa đơn, chứng từ gốc…"
                placeholderShort="Tìm số phiếu…"
                className="md:max-w-xs md:min-w-56"
              />
              <div className="hidden md:flex md:flex-wrap md:items-center md:gap-2">{filterControls}</div>
              <QuickFilterSheet
                iconOnly
                activeCount={activeCount}
                onClearAll={() =>
                  clearUrlParams([
                    'doc_type',
                    'status',
                    'reason_id',
                    'warehouse_id',
                    'company_id',
                    'partner_id',
                    'created_by',
                    'date_from',
                    'date_to',
                  ])
                }
              >
                <div className="space-y-3">{filterControls}</div>
              </QuickFilterSheet>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}

/** Một phiếu ở khổ điện thoại: số phiếu, loại, kho, ngày, trạng thái. */
function StockDocCard({ doc }: { doc: StockDoc }) {
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between gap-2">
        <span className="font-semibold text-primary tabular-nums">{displayDocNo(doc)}</span>
        <StockDocStatusBadge status={doc.status} label={doc.status_label} />
      </div>
      {doc.reverses_doc_id ? <div className="text-xs text-muted-foreground italic">{reversalLabel(doc)}</div> : null}
      <div className="text-sm">
        {doc.doc_type_label}
        {doc.reason_name ? ` · ${doc.reason_name}` : ''}
      </div>
      <div className="text-xs text-muted-foreground">
        {formatDate(doc.doc_date)} · {doc.warehouse_name}
        {doc.to_warehouse_name ? ` sang ${doc.to_warehouse_name}` : ''} · {doc.line_count ?? 0} dòng
      </div>
    </div>
  )
}

interface IdFilterProps {
  value: string
  allValue: string
  onChange: (value: string) => void
}

/** Lọc nhà cung cấp / nơi gia công (`partner_id`): tìm tại máy chủ theo tên; cần `supplier.read`. */
function PartnerFilter({ value, allValue, onChange }: IdFilterProps) {
  const { can } = usePermission()
  const canRead = can('supplier', 'read')
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const selectedId = value !== allValue && /^\d+$/.test(value) ? Number(value) : null
  const { data } = useSupplierSearch(debounced, { enabled: canRead })
  const { data: current } = useSupplierById(selectedId, { enabled: canRead })
  if (!canRead) return null
  const options: SearchSelectOption[] = (data?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))
  if (selectedId && current && !options.some((o) => o.value === value)) options.push({ value, label: current.name })
  return (
    <SearchSelect
      value={selectedId ? value : ''}
      onChange={(next) => onChange(next || allValue)}
      options={options}
      placeholder="Mọi nhà cung cấp"
      clearable
      onSearchChange={setKeyword}
      ariaLabel="Nhà cung cấp, nơi gia công"
      className="w-full md:w-52"
      size="sm"
    />
  )
}

/**
 * Lọc người lập (`created_by` là id TÀI KHOẢN). Luôn có mục *Phiếu tôi lập*; ai có `user.read` thì tìm thêm được tài khoản
 * khác theo tên.
 */
function CreatorFilter({ value, allValue, onChange }: IdFilterProps) {
  const { can } = usePermission()
  const canRead = can('user', 'read')
  const me = useAuthStore((state) => state.user)
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const { data } = useUserSearch(debounced, { enabled: canRead })
  const options: SearchSelectOption[] = me ? [{ value: String(me.id), label: 'Phiếu tôi lập' }] : []
  for (const user of data?.items ?? []) {
    if (String(user.id) !== String(me?.id)) {
      options.push({ value: String(user.id), label: user.full_name || user.code || `#${user.id}`, hint: user.code })
    }
  }
  const selected = value !== allValue && /^\d+$/.test(value) ? value : ''
  if (selected && !options.some((o) => o.value === selected)) options.push({ value: selected, label: `Tài khoản #${selected}` })
  return (
    <SearchSelect
      value={selected}
      onChange={(next) => onChange(next || allValue)}
      options={options}
      placeholder="Mọi người lập"
      clearable
      onSearchChange={canRead ? setKeyword : undefined}
      ariaLabel="Người lập"
      className="w-full md:w-44"
      size="sm"
    />
  )
}
