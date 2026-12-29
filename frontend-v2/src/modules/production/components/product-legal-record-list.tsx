import { Plus } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import type { SortDir } from '@/shared/utils/compare-sort-values'
import { useClientPagination } from '../hooks/use-client-pagination'
import type { LegalCheckRecord, LegalNameDetail } from '../types/legal'
import { buildLegalFilterOptions, filterProductLegalRows, NO_LEGAL_FILTER, sortProductLegalRows } from '../utils/filter-product-legal-rows'
import { ALL } from '../utils/filter-supplier-codes'
import { todayInVietnam } from '../utils/legal-validity'
import { buildProductLegalRows, type ProductLegalRow } from '../utils/product-legal-rows'
import { FilterPick } from './bom-list-filter-fields'
import { ExpiryStateBadge, LegalBlank } from './legal-state-badge'
import { ProductLegalDocumentList } from './product-legal-document-list'
import { ProductLegalRowMenu } from './product-legal-row-menu'

/** Pháp lý được nhắc tới khi bấm một nút: `label` là tên kèm bên được dùng tên. */
export interface LegalNameRef {
  id: number
  label: string
}

interface ProductLegalRecordListProps {
  /** Hồ sơ có giấy tờ tốt nhất: luôn đứng đầu bảng. */
  decided: LegalCheckRecord | undefined
  others: LegalCheckRecord[]
  /** Mọi pháp lý đang gắn trên mã; chưa tải xong hoặc lỗi thì trống, các hồ sơ vẫn hiện theo kết quả kiểm. */
  names: LegalNameDetail[]
  /** Có khi người xem được gắn / bỏ pháp lý. */
  onAttach?: () => void
  onRemove?: (name: LegalNameRef) => void
  /** Có khi người xem được tạo hồ sơ. */
  onAddRecord?: (name: LegalNameRef) => void
}

const hrefOf = (row: ProductLegalRow) => `${appRoutes.production.legalNameDetail(row.id)}${row.recordId ? `#record-${row.recordId}` : ''}`
const refOf = (row: ProductLegalRow): LegalNameRef => ({ id: row.id, label: [row.name, row.company, row.code].filter(Boolean).join(' · ') })

function NameCell({ row }: { row: ProductLegalRow }) {
  return (
    <div className="space-y-1">
      <Link to={hrefOf(row)} aria-label={`Mở pháp lý ${refOf(row).label}`} className="font-medium text-primary hover:underline" onClick={(e) => e.stopPropagation()}>{row.name}</Link>
      {row.code && <div className="text-xs text-muted-foreground">{row.code}</div>}
    </div>
  )
}

function StateCell({ row }: { row: ProductLegalRow }) {
  return (
    <div className="space-y-1">
      {row.stateNote ? <span className="text-muted-foreground">{row.stateNote}</span> : <ExpiryStateBadge state={row.state} label={row.stateLabel} />}
      {row.stopped && <div className="text-xs text-warning">{row.stopped}</div>}
    </div>
  )
}

/** Hồ sơ KHÔNG dùng được chỉ ghi nó dành cho ai, không bày giấy: nhãn xanh *Còn hạn* của giấy đó từng làm người đọc tưởng mã đã có giấy. */
function PapersCell({ row, today }: { row: ProductLegalRow; today: string }) {
  if (row.exclusion) return <span className="text-muted-foreground">{row.exclusion}</span>
  if (!row.recordId) return <LegalBlank />
  return <ProductLegalDocumentList documents={row.documents} today={today} />
}

/**
 * Bảng các pháp lý đang gắn trên mã (duoc-CR-919): mỗi pháp lý một dòng, ô giấy tờ hiện giấy cần để ý nhất. Bấm dòng mở trang pháp lý.
 * Ô tìm và ba ô lọc chạy tại trình duyệt vì mọi pháp lý của mã đã nạp đủ; giữ ở state vì địa chỉ trang đã mang `tab`.
 */
export function ProductLegalRecordList({ decided, others, names, onAttach, onRemove, onAddRecord }: ProductLegalRecordListProps) {
  const navigate = useNavigate()
  const today = todayInVietnam()
  const [keyword, setKeyword] = useState('')
  const [values, setValues] = useState(NO_LEGAL_FILTER)
  const [sort, setSort] = useState<{ by: string; dir: SortDir }>({ by: '', dir: 'asc' })
  const rows = buildProductLegalRows(decided, others, names)
  const options = buildLegalFilterOptions(rows)
  const filterCount = Object.values(values).filter((v) => v !== ALL).length
  const isFiltering = filterCount > 0 || keyword.trim() !== ''
  const shownRows = sortProductLegalRows(filterProductLegalRows(rows, keyword, values), sort.by, sort.dir)
  const { pageRows, pagination } = useClientPagination(shownRows, 'pháp lý', { filterKey: JSON.stringify([keyword, values, sort]) })
  const clearFilters = () => {
    setKeyword('')
    setValues(NO_LEGAL_FILTER)
  }

  const hasActions = Boolean(onRemove) || (Boolean(onAddRecord) && rows.some((r) => r.canAddRecord))
  const renderActions = (row: ProductLegalRow) => (
    <ProductLegalRowMenu
      label={refOf(row).label}
      href={hrefOf(row)}
      onAddRecord={onAddRecord && row.canAddRecord ? () => onAddRecord(refOf(row)) : undefined}
      onRemove={onRemove && (() => onRemove(refOf(row)))}
    />
  )
  const columns: DataTableColumn<ProductLegalRow>[] = [
    { key: 'name', header: 'Tên pháp lý', width: 220, wrap: true, hideable: false, sortable: true, cell: (r) => <NameCell row={r} /> },
    { key: 'company', header: 'Bên được dùng tên', width: 220, wrap: true, sortable: true, cell: (r) => r.company || <LegalBlank /> },
    { key: 'papers', header: 'Giấy tờ', width: 380, wrap: true, sortable: true, cell: (r) => <PapersCell row={r} today={today} /> },
    { key: 'state', header: 'Tình trạng', width: 170, wrap: true, sortable: true, cell: (r) => <StateCell row={r} /> },
  ]
  if (hasActions) {
    columns.push({ key: 'actions', header: 'Thao tác', width: 90, hideable: false, cell: renderActions })
  }

  const attachButton = onAttach && (
    <Button type="button" size="sm" className="max-md:h-8" onClick={onAttach}>
      <Plus className="size-4" />
      Thêm pháp lý
    </Button>
  )
  const renderSearch = (className: string) => (
    <SearchField value={keyword} onChange={setKeyword} placeholder="Tìm tên, bên được dùng tên, số giấy" placeholderShort="Tìm pháp lý…" aria-label="Tìm pháp lý đang gắn" className={className} />
  )
  const renderFilters = (stacked: boolean) => (
    <>
      <FilterPick stacked={stacked} label="Tình trạng" value={values.state} onChange={(state) => setValues((v) => ({ ...v, state }))} options={options.state} />
      <FilterPick stacked={stacked} label="Loại giấy" value={values.docType} onChange={(docType) => setValues((v) => ({ ...v, docType }))} options={options.docType} />
      <FilterPick stacked={stacked} label="Bên được dùng tên" value={values.company} onChange={(company) => setValues((v) => ({ ...v, company }))} options={options.company} width="md:w-60" />
    </>
  )

  return (
    <div className="space-y-3">
      <h4 className="text-sm font-semibold">Pháp lý đang gắn ({rows.length})</h4>
      <DataTable
        toolbarClassName="mb-3 gap-2"
        toolbar={
          <>
            <div className="flex min-w-0 max-w-md flex-1 basis-64">{renderSearch('w-full')}</div>
            <div className="order-last flex basis-full flex-wrap items-center gap-2">{renderFilters(false)}</div>
          </>
        }
        toolbarEnd={attachButton}
        mobileToolbar={
          <div className="flex items-center gap-2">
            {renderSearch('h-8')}
            <QuickFilterSheet activeCount={filterCount} onClearAll={clearFilters} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">{renderFilters(true)}</QuickFilterSheet>
            {attachButton}
          </div>
        }
        filtersActive={isFiltering}
        onResetFilters={clearFilters}
        columns={columns}
        rows={pageRows}
        pagination={pagination}
        sortBy={sort.by}
        sortDir={sort.dir}
        onSortChange={(by, dir) => setSort({ by, dir })}
        getRowId={(r) => r.id}
        idColumn={false}
        storageKey="production.product-legal-names"
        onRowClick={(r) => void navigate(hrefOf(r))}
        getRowHref={hrefOf}
        emptyMessage={isFiltering ? 'Không có pháp lý nào khớp bộ lọc.' : 'Chưa có dữ liệu pháp lý.'}
        mobileCard={(r) => (
          <div className="space-y-2 text-sm">
            <div className="flex items-start justify-between gap-2">
              <NameCell row={r} />
              <div className="flex shrink-0 items-start gap-1">
                <StateCell row={r} />
                {hasActions && renderActions(r)}
              </div>
            </div>
            {r.company && <div className="text-xs text-muted-foreground">{r.company}</div>}
            <PapersCell row={r} today={today} />
          </div>
        )}
      />
    </div>
  )
}
