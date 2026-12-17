import { useMemo } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_CATEGORY } from '@/shared/constants/statuses'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Badge } from '@/shared/ui/badge'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { useLegalNameListParams, LEGAL_NAME_LIST_URL_KEYS as P } from '../hooks/use-legal-name-list-params'
import { useLegalNameList } from '../hooks/use-legal-names'
import type { LegalNameListItem } from '../types/legal'

const ALL = 'all'
/** Số nguyên dương từ URL gõ tay (1,5 hay chữ thì về mặc định, khỏi ăn 422). */
const positiveInt = (raw: string | null, fallback: number) => (Number.isInteger(Number(raw)) && Number(raw) >= 1 ? Number(raw) : fallback)

/**
 * Tab *Tên pháp lý* (B10, phase 03 mục 3.1): danh sách THEO TÊN, lọc / xếp / phân trang tại máy chủ, mọi bộ lọc nằm trên URL (đổi lọc là về trang 1).
 * Máy chủ chỉ nhận ba bộ lọc `q`, `category`, `is_active`; lọc theo bên, phạm vi, tình trạng hạn, công ty nhận hóa đơn chờ BE-3 (danh sách theo hồ sơ).
 * Câu bảng rỗng tách *rỗng vì lọc* và *chưa có tên nào*.
 */
export function LegalNameListTable() {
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
      { key: 'code', header: 'Mã', width: 110, sortable: true, cell: (r) => r.code },
      { key: 'name', header: 'Tên pháp lý', width: 260, wrap: true, sortable: true, hideable: false, cell: (r) => <span className="font-medium">{r.name}</span> },
      //  Không `sortable`: máy chủ xếp theo MÃ loại, nhãn hiện ra lại xếp theo chữ nên thứ tự sẽ lệch (luật xếp cột #8).
      { key: 'category', header: 'Loại', width: 160, cell: (r) => r.category_label },
      { key: 'active_ingredient', header: 'Hoạt chất', width: 220, wrap: true, sortable: true, cell: (r) => r.active_ingredient },
      { key: 'record_count', header: 'Hồ sơ', width: 70, align: 'right', cell: (r) => r.record_count },
      { key: 'product_count', header: 'Mã đang gắn', width: 100, align: 'right', cell: (r) => r.product_count },
      { key: 'is_active', header: 'Đang dùng', width: 95, sortable: true, cell: (r) => (r.is_active ? 'Có' : <Badge variant="secondary">Ngưng</Badge>) },
    ],
    [],
  )

  return (
    <DataTable
      // Một hàng: ô tìm + hai ô lọc bên trái, nhóm nút do bảng vẽ bên phải (Xóa lọc, Tải lại, Cột). 17/12/2026: trước đây hàng lọc
      // nằm ngoài bảng nên nút Tải lại / Cột rớt xuống một hàng riêng.
      toolbarClassName="gap-2"
      filtersActive={filtering}
      onResetFilters={() => { search.setValue(''); setUrl({ [P.category]: null, [P.active]: null, [P.page]: null, q: null }) }}
      toolbar={
        <>
          <SearchField value={search.value} onChange={(v) => { search.setValue(v); if (page !== 1) setUrl({ [P.page]: null }) }} placeholder="Tìm mã, tên, hoạt chất…" className="w-full md:max-w-md md:flex-1 md:basis-64" />
          <Select value={category} onValueChange={setFilter(P.category)}>
            <SelectTrigger className="h-9 w-full md:w-48" aria-label="Loại tên"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Mọi loại</SelectItem>
              {LEGAL_CATEGORY.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
            </SelectContent>
          </Select>
          <Select value={active} onValueChange={setFilter(P.active)}>
            <SelectTrigger className="h-9 w-full md:w-36" aria-label="Đang dùng"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Tất cả</SelectItem>
              <SelectItem value="true">Đang dùng</SelectItem>
              <SelectItem value="false">Ngưng dùng</SelectItem>
            </SelectContent>
          </Select>
        </>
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
      mobileCard={(r) => (
        <div className="space-y-0.5">
          <div className="font-medium">{r.name}</div>
          <div className="text-xs text-muted-foreground">{r.code} · {r.category_label}</div>
          <div className="text-xs text-muted-foreground">{r.record_count} hồ sơ · {r.product_count} mã{r.is_active ? '' : ' · Ngưng'}</div>
        </div>
      )}
      pagination={{ page, pageSize, total: data?.total ?? 0, onPageChange: (n) => setUrl({ [P.page]: n > 1 ? String(n) : null }), onPageSizeChange: (s) => setUrl({ [P.size]: String(s), [P.page]: null }), unitLabel: 'tên' }}
    />
  )
}
