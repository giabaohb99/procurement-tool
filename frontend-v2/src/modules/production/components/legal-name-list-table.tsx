import { useMemo, type ReactNode } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { CrudMobileToolbar } from '@/shared/crud/crud-mobile-toolbar'
import type { QuickFilterConfig } from '@/shared/crud/types'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_CATEGORY } from '@/shared/constants/statuses'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { useLegalNameListParams, LEGAL_NAME_LIST_URL_KEYS as P } from '../hooks/use-legal-name-list-params'
import { useLegalNameList } from '../hooks/use-legal-names'
import type { LegalNameListItem } from '../types/legal'
import { LegalNameListCard } from './legal-list-cards'
import { LegalActiveBadge, LegalBlank, LegalCategoryBadge } from './legal-state-badge'

const ALL = 'all'
/** Số nguyên dương từ URL gõ tay (1,5 hay chữ thì về mặc định, khỏi ăn 422). */
const positiveInt = (raw: string | null, fallback: number) => (Number.isInteger(Number(raw)) && Number(raw) >= 1 ? Number(raw) : fallback)

/** Nhãn các bộ lọc đang bật, vẽ thành dải chip dưới thanh công cụ điện thoại. */
const CHIP_FILTERS: QuickFilterConfig[] = [
  { key: P.category, label: 'Loại', type: 'select', options: LEGAL_CATEGORY.map((o) => ({ value: o.value, label: o.label })) },
  { key: P.active, label: 'Trạng thái', type: 'select', options: [{ value: 'true', label: 'Đang dùng' }, { value: 'false', label: 'Ngưng dùng' }] },
]

interface LegalNameListTableProps {
  /** Ô chọn *Cách xem* của trang, đứng đầu thanh công cụ màn rộng. */
  viewSelect?: ReactNode
  /** Nút *Thêm* và nút *Xuất Excel* của thanh công cụ điện thoại; màn rộng hai nút này nằm ở đầu trang. */
  mobileAddButton?: ReactNode
  mobileExtraButton?: ReactNode
}

/**
 * Tab *Tên pháp lý* (B10, phase 03 mục 3.1): danh sách THEO TÊN, lọc / xếp / phân trang tại máy chủ, mọi bộ lọc nằm trên URL (đổi lọc là về trang 1).
 * Máy chủ chỉ nhận ba bộ lọc `q`, `category`, `is_active`; lọc theo bên, phạm vi, tình trạng hạn, công ty nhận hóa đơn nằm ở cách xem *Theo hồ sơ*.
 * Câu bảng rỗng tách *rỗng vì lọc* và *chưa có tên nào*.
 */
export function LegalNameListTable({ viewSelect, mobileAddButton, mobileExtraButton }: LegalNameListTableProps) {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const setUrl = useSetUrlParams()
  const search = useUrlSearchParam()
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const base = useLegalNameListParams()
  const page = positiveInt(searchParams.get(P.page), 1)
  const pageSize = Math.min(5000, positiveInt(searchParams.get(P.size), appConfig.defaultPageSize))
  const category = base.category === undefined ? ALL : String(base.category)
  const active = base.is_active === undefined ? ALL : String(base.is_active)
  const filtering = Boolean(base.q) || category !== ALL || active !== ALL
  const { data, isLoading, isError, refetch } = useLegalNameList({ ...base, page, page_size: pageSize })
  const setFilter = (key: string) => (v: string) => setUrl({ [key]: v === ALL ? null : v, [P.page]: null })

  const columns = useMemo<DataTableColumn<LegalNameListItem>[]>(
    () => [
      //  Tên là thứ người dùng tìm; mã (dạng `LN-<chuỗi>` do máy sinh) chỉ để đối chiếu nên nằm dòng phụ, chữ nhỏ. 17/12/2026 (anh Được:
      //  "nhìn chán phèo"): bỏ cột Mã đứng riêng, loại và trạng thái thành nhãn màu, ô trống có gạch mờ, số 0 ghi bằng chữ.
      {
        key: 'name', header: 'Tên pháp lý', width: 340, sortable: true, hideable: false,
        cell: (r) => (
          <div className="min-w-0 py-0.5">
            <div className="truncate font-medium text-foreground" title={r.name}>{r.name}</div>
            <div className="truncate font-mono text-[11px] text-muted-foreground" title={r.code}>{r.code}</div>
          </div>
        ),
      },
      //  Không `sortable`: máy chủ xếp theo MÃ loại, nhãn hiện ra lại xếp theo chữ nên thứ tự sẽ lệch (luật xếp cột #8).
      {
        key: 'category', header: 'Loại', width: 190,
        cell: (r) => <LegalCategoryBadge category={r.category} label={r.category_label} />,
      },
      { key: 'active_ingredient', header: 'Hoạt chất', width: 260, wrap: true, sortable: true, cell: (r) => r.active_ingredient || <LegalBlank /> },
      {
        //  Mỗi pháp lý một hồ sơ (duoc-CR-919) nên đếm hồ sơ hết nghĩa; bên được dùng tên mới phân biệt được các pháp lý trùng tên.
        key: 'lessee_names', header: 'Bên được dùng tên', width: 260, wrap: true,
        cell: (r) => (r.record_count > 0 ? r.lessee_names || <LegalBlank /> : <span className="text-xs text-warning">Chưa có hồ sơ</span>),
      },
      {
        key: 'product_count', header: 'Mã đang gắn', width: 120, align: 'right', headerAlign: 'right',
        cell: (r) => (r.product_count > 0 ? <span className="font-medium tabular-nums">{r.product_count}</span> : <span className="text-xs text-muted-foreground">Chưa gắn</span>),
      },
      {
        key: 'is_active', header: 'Trạng thái', width: 120, sortable: true,
        cell: (r) => <LegalActiveBadge active={r.is_active} />,
      },
    ],
    [],
  )

  const clearFilters = () => { search.setValue(''); setUrl({ [P.category]: null, [P.active]: null, [P.page]: null, q: null }) }
  const onSearchChange = (v: string) => { search.setValue(v); if (page !== 1) setUrl({ [P.page]: null }) }
  //  Hai ô lọc dùng chung cho thanh màn rộng và tờ *Bộ lọc* ở điện thoại.
  const categorySelect = (
    <Select value={category} onValueChange={setFilter(P.category)}>
      <SelectTrigger className="h-9 w-full md:w-48" aria-label="Loại tên"><SelectValue /></SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Mọi loại</SelectItem>
        {LEGAL_CATEGORY.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
  const activeSelect = (
    <Select value={active} onValueChange={setFilter(P.active)}>
      <SelectTrigger className="h-9 w-full md:w-36" aria-label="Đang dùng"><SelectValue /></SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Tất cả</SelectItem>
        <SelectItem value="true">Đang dùng</SelectItem>
        <SelectItem value="false">Ngưng dùng</SelectItem>
      </SelectContent>
    </Select>
  )

  return (
    <DataTable
      // Một hàng: ô tìm + hai ô lọc bên trái, nhóm nút do bảng vẽ bên phải (Xóa lọc, Tải lại, Cột). 17/12/2026: trước đây hàng lọc
      // nằm ngoài bảng nên nút Tải lại / Cột rớt xuống một hàng riêng.
      toolbarClassName="gap-2"
      filtersActive={filtering}
      onResetFilters={clearFilters}
      toolbar={
        <>
          {viewSelect}
          <SearchField value={search.value} onChange={onSearchChange} placeholder="Tìm mã, tên, hoạt chất…" className="w-full md:max-w-md md:flex-1 md:basis-64" />
          {categorySelect}
          {activeSelect}
        </>
      }
      mobileToolbar={
        <CrudMobileToolbar
          search={<SearchField value={search.value} onChange={onSearchChange} placeholder="Tìm mã, tên, hoạt chất…" className="h-9" />}
          addButton={mobileAddButton}
          extraButton={mobileExtraButton}
          filterButton={
            <QuickFilterSheet activeCount={(category === ALL ? 0 : 1) + (active === ALL ? 0 : 1)} onClearAll={clearFilters} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
              <QuickFilterField label="Loại tên">{categorySelect}</QuickFilterField>
              <QuickFilterField label="Trạng thái">{activeSelect}</QuickFilterField>
            </QuickFilterSheet>
          }
          columns={columns}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          quickFilters={CHIP_FILTERS}
          getQuickValue={(key) => (key === P.category ? category : active)}
          onClearQuick={(key) => setFilter(key)(ALL)}
          onClearAll={clearFilters}
          total={data?.total}
          unitLabel="tên pháp lý"
          loading={isLoading}
        />
      }
      columns={columns}
      rows={data?.items}
      getRowId={(r) => r.id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      onRefresh={() => void refetch()}
      onRowClick={(r) => void navigate(appRoutes.production.legalNameDetail(r.id))}
      sortBy={sortBy}
      sortDir={sortDir}
      onSortChange={handleSortChange}
      storageKey="production.legal-names"
      emptyMessage={filtering ? 'Không có tên pháp lý nào khớp bộ lọc.' : 'Chưa có tên pháp lý nào.'}
      mobileSort
      mobileCard={(r) => <LegalNameListCard item={r} />}
      pagination={{ page, pageSize, total: data?.total ?? 0, onPageChange: (n) => setUrl({ [P.page]: n > 1 ? String(n) : null }), onPageSizeChange: (s) => setUrl({ [P.size]: String(s), [P.page]: null }), unitLabel: 'tên' }}
    />
  )
}
