import { Plus } from 'lucide-react'
import { useMemo, useRef, useState, type ReactNode } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { PermissionGate } from '@/core/authorization/permission-gate'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { AdvancedFilterSection } from '@/shared/ui/advanced-filter-section'
import {
  ConditionalFilter,
  FilterProvider,
  useFilterQuery,
  useOptionalFilterContext,
} from '@/shared/conditional-filter'
import { DataTable } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useScrolled } from '@/shared/hooks/use-scrolled'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useSearchTelemetry } from '@/core/telemetry/use-search-telemetry'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { CrudFormDialog } from './crud-form-dialog'
import { CrudSelectionBar } from './crud-selection-bar'
import { CrudMobileAddButton, CrudMobileToolbar } from './crud-mobile-toolbar'
import { resolveSort } from './resolve-sort'
import type { CrudConfig, CrudOption, CrudRecord } from './types'
import { useCrudList, useCrudSourceOptions } from './use-crud'
import { useCrudSelection } from './use-crud-selection'

interface CrudListPageProps<T> {
  config: CrudConfig<T>
  /**
   * Chèn giữa TIÊU ĐỀ và bảng — chỗ cho thanh chuyển màn của những phân hệ gom
   * nhiều màn vào một mục menu (cụm Nghỉ phép, xem `LeaveSectionTabs`).
   *
   * Không nhét vào `renderToolbarExtra`: khe đó nằm trong nhóm NÚT bên phải
   * tiêu đề, còn thanh tab phải chạy hết bề ngang và đứng thành một dải riêng.
   */
  /**
   * Thứ đặt TRÊN tiêu đề trang, ở đúng mép trên khung — dùng cho dải tab chuyển giữa các màn anh em (vd dải tab
   * Thiết lập của Nhân sự, duoc-CR-754). Đặt ở đây chứ không ở `beforeContent` để dải đứng YÊN một chỗ khi chuyển
   * màn: tiêu đề / mô tả / cụm nút mỗi màn cao khác nhau, đặt dưới chúng là dải nhảy lên xuống mỗi lần bấm tab.
   */
  topContent?: ReactNode
  /**
   * Hàng tiêu đề GỌN cho màn nằm trong một cụm tab (vd Thiết lập Nhân sự, `topContent` là dải tab): tiêu đề ẩn khỏi
   * mắt (tab đang sáng đã nói tên màn) và câu mô tả gói MỘT dòng (cắt "…") — mọi màn trong cụm có hàng tiêu đề CÙNG
   * chiều cao, bảng bắt đầu đúng một chỗ khi chuyển tab (duoc-CR-754).
   */
  compactHeader?: boolean
  beforeContent?: ReactNode
  /**
   * Class thêm cho DẢI thanh công cụ — dùng để GHIM nó lên đầu khung cuộn ở khổ
   * điện thoại.
   *
   * ⚠️ Mốc `top` do TRANG khai, không phải khung này: nó bằng đúng chiều cao
   * của thứ đang ghim phía trên (`beforeContent`), mà chỉ trang mới biết mình
   * dựng mấy hàng điều hướng. Xem `list-sticky.ts`.
   */
  toolbarClassName?: string
}

export function CrudListPage<T extends CrudRecord>({
  config,
  topContent,
  compactHeader,
  beforeContent,
  toolbarClassName,
}: CrudListPageProps<T>) {
  /**
   * Bấm "Áp dụng" ở bộ lọc nâng cao là VIẾT LẠI toàn bộ query string, chỉ chừa lại
   * `searchParamName` + `preserveParams` (xem `use-filter-url-sync.ts`). Khai thiếu tên nào
   * thì tên đó bay khỏi URL — trước đây màn Hợp đồng mất sạch lọc nhanh và thứ tự sắp xếp
   * mỗi lần thêm một điều kiện nâng cao.
   *
   * Khóa lọc nhanh và `sort_by`/`sort_dir` do chính `CrudListContent` sinh ra nên gom sẵn ở
   * đây, khỏi bắt từng màn tự nhớ khai lại.
   */
  const filterConfig = useMemo(() => {
    if (!config.filterConfig) return undefined
    const auto = [...(config.quickFilters ?? []).map((qf) => qf.key), 'sort_by', 'sort_dir']
    return {
      ...config.filterConfig,
      preserveParams: [...new Set([...(config.filterConfig.preserveParams ?? []), ...auto])],
    }
  }, [config.filterConfig, config.quickFilters])

  if (filterConfig) {
    return (
      <FilterProvider config={filterConfig}>
        <CrudListContent
          config={config}
          topContent={topContent}
          compactHeader={compactHeader}
          beforeContent={beforeContent}
          toolbarClassName={toolbarClassName}
        />
      </FilterProvider>
    )
  }

  return (
    <CrudListContent
      config={config}
      topContent={topContent}
      compactHeader={compactHeader}
      beforeContent={beforeContent}
      toolbarClassName={toolbarClassName}
    />
  )
}

function CrudListContent<T extends CrudRecord>({
  config,
  topContent,
  compactHeader,
  beforeContent,
  toolbarClassName,
}: CrudListPageProps<T>) {
  const navigate = useNavigate()
  const { can } = usePermission()
  const [searchParams, setSearchParams] = useSearchParams()
  const idKey = (config.idKey as string) || 'id'
  const searchParamName = config.searchParam || 'name'

  //  URL thắng; chưa ai bấm tiêu đề cột thì rơi về `defaultSort` của danh mục.
  //  Luật đầy đủ + bốn cái bẫy nằm ở `resolve-sort.ts`.
  const { by: sortBy, dir: sortDir } = resolveSort(searchParams, config)

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  // Trạng thái popup Thêm/Sửa: undefined = đóng · null = THÊM mới · bản ghi = SỬA.
  const [formItem, setFormItem] = useState<T | null | undefined>(undefined)

  //  Dải ghim đầu trang đổ bóng khi có nội dung trôi bên dưới — xem
  //  `toolbarClassName`. Đo ở khối bọc vì nó nằm cùng khung cuộn với dải ghim.
  const stickyRef = useRef<HTMLDivElement>(null)
  const scrolled = useScrolled(stickyRef)

  //  `useOptionalFilterContext` chứ không bản bắt buộc: màn không khai
  //  `filterConfig` thì không có `FilterProvider` bọc ngoài, và bản bắt buộc sẽ
  //  ném lỗi làm trắng cả trang.
  const filter = useOptionalFilterContext()
  const { queryParams, queryKey } = useFilterQuery()
  const [page, setPage] = usePageResetOnFilterChange([queryKey, debouncedValue, searchParams.toString()])

  const params: ListParams = { page, page_size: pageSize, ...config.fixedListParams, ...queryParams }
  if (debouncedValue) {
    params[searchParamName] = debouncedValue
  }
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }

  //  Ô lọc nhanh người xem được thấy. Ô khai `permission` mà người xem thiếu quyền
  //  thì bỏ hẳn: khỏi hàng ô, khỏi số đếm huy hiệu, và khỏi tham số gửi máy chủ —
  //  kẻo đường dẫn ai gửi kèm `company_id=` âm thầm thu hẹp bảng (bao-CR-818).
  const visibleQuickFilters = (config.quickFilters ?? []).filter(
    (qf) => !qf.permission || can(qf.permission.entity, qf.permission.action),
  )

  // Merge quick filters from URL params
  for (const qf of visibleQuickFilters) {
    const val = searchParams.get(qf.key)
    if (val !== null && val !== '') {
      params[qf.key] = val
    }
  }

  //  Bộ tham số của danh sách trừ phân trang: nút Xuất Excel của màn xuất đúng thứ đang xem.
  const listParams: Record<string, unknown> = { ...params }
  delete listParams.page
  delete listParams.page_size
  const toolbarCtx = { listParams }

  const { data, isLoading, isError, isFetching } = useCrudList<T>(config.apiPath, params, {
    staleTime: config.listStaleTime,
  })
  const selection = useCrudSelection(config, data?.items)
  //  Xóa hết trang cuối (duoc-CR-909) thì lùi về trang cuối còn lại, không đứng ở trang trống.
  const lastPage = Math.max(1, Math.ceil((data?.total ?? 0) / pageSize))
  if (data && !isFetching && page > lastPage) setPage(lastPage)
  useSearchTelemetry(debouncedValue, data?.total, isFetching) // duoc-CR-641

  const handleRowClick = (row: T) => {
    // Mở popup Sửa tại chỗ, hoặc điều hướng sang trang chi tiết (mặc định).
    if (config.openFormOnRowClick) {
      setFormItem(row)
    } else if (config.detailRoute) {
      navigate(config.detailRoute(row[idKey] as string | number))
    }
  }

  const handleAdd = () => {
    trackUiAction(UI_ACTION_CODE.CREATE_NEW)
    if (config.createRoute) navigate(config.createRoute)
    else setFormItem(null)
  }

  const handleSortChange = (newSortBy: string, newSortDir: 'asc' | 'desc') => {
    const nextParams = new URLSearchParams(searchParams)
    //  Khóa cột rỗng = nhịp thứ ba của tiêu đề cột: thôi sắp xếp. Phải XÓA tham
    //  số chứ đừng ghi chuỗi rỗng, kẻo đường dẫn gửi cho nhau còn dính
    //  `?sort_by=&sort_dir=asc`, đọc như đang sắp xếp theo một cột không tên.
    if (newSortBy) {
      nextParams.set('sort_by', newSortBy)
      nextParams.set('sort_dir', newSortDir)
    } else {
      nextParams.delete('sort_by')
      nextParams.delete('sort_dir')
    }
    setSearchParams(nextParams)
  }

  const handleQuickFilterChange = (key: string, value: string) => {
    if (value && value !== 'all') trackUiAction(UI_ACTION_CODE.QUICK_FILTER)
    const nextParams = new URLSearchParams(searchParams)
    if (value && value !== 'all') {
      nextParams.set(key, value)
    } else {
      nextParams.delete(key)
    }
    setSearchParams(nextParams)
  }

  //  Ô lọc nhanh dựng MỘT LẦN rồi đặt vào một trong hai chỗ tùy khổ màn: hàng
  //  ngang (khổ rộng) hoặc tờ trượt "Bộ lọc" (khổ hẹp). Dựng hai bản rồi ẩn bớt
  //  bằng `md:hidden` thì mỗi ô nằm hai lần trong cây DOM — trình đọc màn hình
  //  đọc cả hai, và mọi bài kiểm tìm theo tên đều vớ phải hai kết quả.
  //  `sourceUrl` (bao-CR-818): ô nạp lựa chọn từ máy chủ (vd *Công ty ký* đọc `/api/companies`).
  const quickFilterSelects = visibleQuickFilters
    .filter((qf) => qf.type === 'select' && (qf.options || qf.sourceUrl))
    .map((qf) => ({
      key: qf.key,
      label: qf.label,
      node: (
        <QuickFilterSelect
          label={qf.label}
          allLabel={qf.allLabel}
          compact={config.compactQuickFilters}
          value={searchParams.get(qf.key) || 'all'}
          options={qf.options}
          sourceUrl={qf.sourceUrl}
          onChange={(v) => handleQuickFilterChange(qf.key, v)}
        />
      ),
    }))

  //  Đếm để gắn huy hiệu lên nút "Bộ lọc": không có nó thì người dùng thấy nút
  //  trơn mà danh sách vẫn đang bị thu hẹp, rồi đi tìm lỗi ở dữ liệu.
  const activeQuickFilters = visibleQuickFilters.filter((qf) => {
    const val = searchParams.get(qf.key)
    return Boolean(val) && val !== 'all'
  }).length

  //  Bảng đang bị thu hẹp bởi bất kỳ đường nào — ô tìm, ô lọc nhanh, hay điều
  //  kiện nâng cao. Quyết định câu nói khi bảng rỗng.
  const mobileToolbarOn = Boolean(config.mobileToolbar && config.mobileCard)
  const isFiltering =
    Boolean(debouncedValue) || activeQuickFilters > 0 || (filter?.activeCount ?? 0) > 0

  //  Gỡ mọi bộ lọc trong MỘT lần ghi URL: mỗi ô tự ghi thì các lần cùng xuất phát từ bản cũ, lần sau đè lần trước nên sót bộ lọc
  //  (duoc-CR-867). `reset` gọi TRƯỚC (nó dọn bản nháp và cũng ghi URL), lần ghi dưới đây là lần cuối nên thắng.
  const clearAllFilters = () => {
    filter?.reset()
    const quickKeys = new Set((config.quickFilters ?? []).map((qf) => qf.key))
    const nextParams = new URLSearchParams(searchParams)
    for (const key of [...nextParams.keys()]) {
      if (quickKeys.has(key) || key.includes('__') || key === 'conjunction') nextParams.delete(key)
    }
    setSearchParams(nextParams)
  }
  //  Ô lọc chính bày thẳng ở thanh công cụ điện thoại thì không lặp lại trong tờ Bộ lọc, trong số đếm và trong dải chip.
  const isPinned = (qf: { key: string }) =>
    mobileToolbarOn && Boolean(config.quickFilters?.find((q) => q.key === qf.key)?.mobilePinned)
  const pinnedFilters = visibleQuickFilters.filter(isPinned)
  const activePinned = pinnedFilters.filter((qf) => (searchParams.get(qf.key) || 'all') !== 'all').length
  const hasFilterSheet = quickFilterSelects.length > 0 || Boolean(config.filterConfig)
  const filterSheetBody = (
    <>
      {quickFilterSelects.filter((qf) => !isPinned(qf)).map((qf) => (
        <QuickFilterField key={qf.key} label={qf.label}>
          {qf.node}
        </QuickFilterField>
      ))}
      {config.filterConfig && <AdvancedFilterSection />}
    </>
  )

  return (
    //  ⚠️ `fill` chỉ bật từ `md`: ở khổ hẹp màn nào khai `mobileCard` sẽ dựng một
    //  danh sách thẻ dài, mà `fill` nhét nó vào một khe vài trăm pixel và biến
    //  thành cuộn LỒNG — vuốt trúng mép ngoài khe thì trang không nhúc nhích.
    <PageContainer fill className="max-md:h-auto">
      {topContent}
      {/*  `mobileToolbar`: nút Thêm dọn xuống hàng công cụ, cụm nút ở đầu trang ẩn đi — bỏ luôn khe `mb-5` của hàng rỗng. */}
      <div className={mobileToolbarOn ? 'max-md:hidden' : undefined}>
      <PageHeader
        title={config.title}
        hideTitle={compactHeader}
        //  ⚠️ Dòng mô tả ẨN ở khổ hẹp. Nó là câu GIỚI THIỆU màn — đọc một lần
        //  rồi thôi — nhưng ngốn hai dòng (~60px) ở đầu MỌI lần mở màn, ngay
        //  phía trên thứ người ta thật sự vào đây để xem. Trên màn rộng 60px đó
        //  không lấy chỗ của ai nên vẫn giữ. Cùng cách hai màn viết tay
        //  (Đơn nghỉ phép · Phiếu đặt phòng) đã làm.
        //
        //  ⚠️ Giữ `undefined` khi màn không khai mô tả — `description` là tùy
        //  chọn và **phần lớn màn CRUD không khai**. Bọc vô điều kiện thì
        //  `PageHeader` nhận một phần tử JSX (luôn truthy) rồi dựng khối mô tả
        //  RỖNG kèm `mt-1`, tức mọi màn đó ăn thêm một khe thừa vì một câu
        //  không tồn tại.
        description={
          compactHeader && config.description ? (
            //  Tiêu đề đã ẩn: mô tả MỘT dòng (cắt "…", rê chuột xem đủ) cao ~24px, thấp hơn nút nên không đẩy bảng xuống.
            <span className="block max-w-[60rem] truncate max-md:hidden" title={config.description}>
              {config.description}
            </span>
          ) : config.description ? (
            <span className="max-md:hidden">{config.description}</span>
          ) : undefined
        }
        actions={
          //  Khổ hẹp: cụm nút chiếm trọn hàng và nút "Thêm" giãn hết phần còn
          //  lại — hành động chính của màn phải là thứ dễ chạm nhất.
          <div className="flex items-center gap-2 max-md:w-full">
            {config.renderToolbarExtra?.(toolbarCtx)}

            <PermissionGate entity={config.entity} action="create">
              <Button
                className="max-md:flex-1"
                onClick={handleAdd}
              >
                <Plus className="mr-1.5 size-4" /> Thêm {config.unitLabel}
              </Button>
            </PermissionGate>
          </div>
        }
      />
      </div>

      {/*  `group` + `data-scrolled` là đường dẫn tín hiệu "đã cuộn" xuống tới
           dải ghim nằm sâu bên trong (thanh công cụ do `DataTable` vẽ, tầng này
           không với tới bằng prop). Bóng đổ của dải đó đọc thuộc tính này. Dựng
           sẵn cho mọi màn CRUD — không ghim gì thì nó chỉ là một khối flex. */}
      <div
        ref={stickyRef}
        data-scrolled={scrolled ? '' : undefined}
        className="group flex min-h-0 flex-1 flex-col"
      >
        {beforeContent}

        <Card className="flex min-h-0 w-full min-w-0 flex-1 flex-col p-3 md:p-4">
        <DataTable
          fillHeight
          columns={selection.columns}
          rows={data?.items}
          getRowId={(row: T) => String(row[idKey])}
          isLoading={isLoading}
          isError={isError}
          //  ⚠️ Câu "bảng rỗng" phải PHÂN BIỆT *rỗng vì bộ lọc* với *rỗng vì
          //  chưa có gì*. Một câu chung cho cả hai thì người vừa gõ nhầm một
          //  chữ đọc ra "chưa có dữ liệu" rồi tin là vậy — và ở màn danh mục,
          //  điều đó dẫn thẳng tới việc họ đi khai lại một bản ghi đã tồn tại.
          emptyMessage={
            isFiltering
              ? `Không có ${config.unitLabel} nào khớp bộ lọc.`
              : `Chưa có ${config.unitLabel} nào. Bấm "Thêm ${config.unitLabel}" để tạo.`
          }
          storageKey={config.storageKey}
          idColumn={config.idColumn}
          toolbarClassName={cn(config.compactQuickFilters && 'md:gap-2', toolbarClassName)}
          onRowClick={handleRowClick}
          //  Chỉ những danh mục KHAI mới đổi sang thẻ ở khổ hẹp — xem
          //  `CrudConfig.mobileCard`.
          mobileCard={config.mobileCard}
          mobileSort={config.mobileSort}
          //  duoc-CR-833: thanh công cụ gọn riêng của khổ điện thoại — chỉ khi màn khai `mobileToolbar` (kèm `mobileCard`).
          mobileToolbar={
            mobileToolbarOn ? (
              <CrudMobileToolbar
                search={
                  config.hideSearch ? undefined : (
                    <SearchField
                      value={keyword}
                      onChange={setKeyword}
                      placeholder={config.searchPlaceholder || `Tìm ${config.unitLabel}…`}
                      className="h-9"
                    />
                  )
                }
                addButton={
                  <PermissionGate entity={config.entity} action="create">
                    <CrudMobileAddButton label="Thêm" onClick={handleAdd} />
                  </PermissionGate>
                }
                filterButton={
                  hasFilterSheet ? (
                    <QuickFilterSheet
                      activeCount={activeQuickFilters - activePinned + (filter?.activeCount ?? 0)}
                      onClearAll={clearAllFilters}
                      onApply={filter?.apply}
                      //  duoc-CR-856: nút phễu 32px (chấm báo đang lọc) để cụm nút vừa một hàng với số bản ghi ở máy 390px.
                      iconOnly
                      triggerClassName="size-8 [&_svg]:size-3.5"
                    >
                      {filterSheetBody}
                    </QuickFilterSheet>
                  ) : undefined
                }
                extraButton={config.renderMobileToolbarExtra?.(toolbarCtx)}
                columns={config.columns}
                sortBy={sortBy}
                sortDir={sortDir}
                onSortChange={handleSortChange}
                pinnedFilters={quickFilterSelects.filter(isPinned)}
                quickFilters={visibleQuickFilters.filter((qf) => !isPinned(qf))}
                getQuickValue={(key) => searchParams.get(key) ?? ''}
                onClearQuick={(key) => handleQuickFilterChange(key, '')}
                onClearAll={clearAllFilters}
                total={data?.total}
                unitLabel={config.unitLabel}
                loading={isLoading}
              />
            ) : undefined
          }
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: config.unitLabel,
          }}
          toolbar={
            <>
              {/*  ⚠️ Bề rộng cứng `w-64` chỉ áp từ `md`. Dưới ngưỡng đó ô tìm là
                   `flex-1` với `flex-basis: 0` nên nó co theo phần còn thừa.

                   ⚠️ Nhưng phải có SÀN (`min-w-40`), nếu không nó co tới mức vô
                   dụng đúng lúc cần nhất: hàng công cụ mọc thêm nút "Xóa lọc"
                   NGAY KHI bắt đầu lọc, và bốn nút một hàng trên máy 390px bóp ô
                   tìm còn **73px** — tức hễ lọc một phát là ô tìm hỏng, đúng lúc
                   người ta hay muốn gõ thêm từ khóa để thu hẹp tiếp. Có sàn thì
                   cụm nút rớt xuống hàng riêng, hai hàng nhưng cả hai dùng được.
                   Chưa lọc gì (trạng thái thường ngày) vẫn đúng một hàng. */}
              {!config.hideSearch && (
                <SearchField
                  value={keyword}
                  onChange={setKeyword}
                  placeholder={config.searchPlaceholder || `Tìm ${config.unitLabel}…`}
                  //  `compactQuickFilters`: ô tìm co lại nhường chỗ cho các ô lọc, màn rộng thì giãn tới bề rộng thường.
                  className={
                    config.compactQuickFilters
                      ? 'min-w-40 max-w-64 max-md:max-w-none'
                      : 'max-md:min-w-40 md:w-64 md:max-w-sm md:flex-none'
                  }
                />
              )}

              {/*  Khổ hẹp: mọi ô lọc dọn vào tờ trượt, hàng công cụ còn một dòng.
                   Cùng khuôn với bốn màn Thu mua và cụm Nghỉ phép. */}
              {hasFilterSheet && (
                <QuickFilterSheet
                  activeCount={activeQuickFilters + (filter?.activeCount ?? 0)}
                  onClearAll={clearAllFilters}
                  onApply={filter?.apply}
                >
                  {filterSheetBody}
                </QuickFilterSheet>
              )}

              {/*  Cùng những ô chọn ấy dựng lần thứ hai cho hàng ngang khổ rộng.
                   State nằm trên URL nên hai bản luôn nói cùng một giá trị.
                   `contents` (duoc-CR-870): từng ô tự xuống hàng cạnh ô tìm; gom thành một khối thì cả dãy rớt xuống dưới,
                   ô tìm đứng một mình một hàng ở laptop. */}
              <div className="hidden md:contents">
                {quickFilterSelects.map((qf) => (
                  <span key={qf.key}>{qf.node}</span>
                ))}
                {config.filterConfig && <ConditionalFilter />}
              </div>
            </>
          }
        />
        {config.renderSelectionActions && selection.selectedIds.length > 0 && (
          <CrudSelectionBar count={selection.selectedIds.length} unitLabel={config.unitLabel} onClear={selection.clear}>
            {config.renderSelectionActions({ ...toolbarCtx, selectedIds: selection.selectedIds, replace: selection.replace })}
          </CrudSelectionBar>
        )}
        </Card>
      </div>

      {/* Form riêng nếu config khai `FormDialog` (vd Tài xế), ngược lại dùng form generic.
          Chỉ dựng khi MỞ để hộp thoại nạp state sạch mỗi lần (khỏi cần effect reset).
          `formItem`: null = Thêm mới · bản ghi = Sửa. */}
      {formItem !== undefined &&
        (() => {
          const FormDialog = config.FormDialog ?? CrudFormDialog
          return (
            <FormDialog
              open
              onOpenChange={(next) => !next && setFormItem(undefined)}
              config={config}
              item={formItem ?? undefined}
            />
          )
        })()}
    </PageContainer>
  )
}

/** Một ô lọc nhanh dạng chọn: lựa chọn tĩnh (`options`) hoặc nạp từ máy chủ (`sourceUrl`, khóa `id` / `name`). */
function QuickFilterSelect({
  label,
  allLabel,
  compact,
  value,
  options,
  sourceUrl,
  onChange,
}: {
  label: string
  allLabel?: string
  compact?: boolean
  value: string
  options?: CrudOption[]
  sourceUrl?: string
  onChange: (value: string) => void
}) {
  const { data: remote } = useCrudSourceOptions(sourceUrl && !options ? { url: sourceUrl } : undefined)
  const items = options ?? remote ?? []
  const allText = allLabel ?? `Tất cả ${label.toLowerCase()}`
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger className={cn('h-9 w-full text-xs', compact ? 'md:w-auto md:max-w-40 md:gap-1 md:px-2.5' : 'md:w-40')} aria-label={label}>
        <SelectValue placeholder={label}>
          {compact && value === 'all' ? (
            <>
              <span className="max-md:hidden">{label}</span>
              <span className="md:hidden">{allText}</span>
            </>
          ) : undefined}
        </SelectValue>
      </SelectTrigger>
      <SelectContent>
        <SelectItem value="all">{allText}</SelectItem>
        {items.map((opt) => (
          <SelectItem key={String(opt.value)} value={String(opt.value)}>
            {opt.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}
