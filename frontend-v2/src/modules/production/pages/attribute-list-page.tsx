import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { CrudMobileAddButton } from '@/shared/crud/crud-mobile-toolbar'
import { DataTable } from '@/shared/data-table'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import { stripDiacritics } from '@/shared/utils/vn-text'
import { AttributeCreateDialog } from '../components/attribute-create-dialog'
import { AttributeGroupListCard } from '../components/attribute-group-list-card'
import { AttributeListCard } from '../components/attribute-list-card'
import { AttributeSectionDialog } from '../components/attribute-section-dialog'
import { AttributeSectionList } from '../components/attribute-section-list'
import { AttributeTemplateTable } from '../components/attribute-template-table'
import { ATTRIBUTE_COLUMNS, sortAttributeRows, type AttributeRow } from '../config/attribute-columns'
import { ATTRIBUTE_GROUP_COLUMNS, buildAttributeGroupRows } from '../config/attribute-group-columns'
import { useAttributes, useAttributeUsage, useItemGroupRefs } from '../hooks/use-attributes'

/**
 * Màn *Thuộc tính sản phẩm* (duoc-CR-886), bốn cách xem: *Theo thuộc tính* (từ điển cổ chai, dung tích, màu...) và *Theo phân loại*
 * (mã thuộc phân loại đó có sẵn những ô nào), *Nhóm* (các thẻ ô nhập ở trang sản phẩm, duoc-CR-895), *Mẫu có sẵn* (bộ giá trị điền sẵn khi thêm mã, duoc-CR-894). Từ điển đã nạp đủ một lần nên tìm, xếp và chia
 * trang ngay tại trình duyệt.
 * Xem cần `product.read` (mục menu gác); thêm thuộc tính cần `product.approve`, thêm mẫu cần `product.write`.
 */
export function AttributeListPage() {
  const { can } = usePermission()
  const isMobile = useIsMobile()
  const navigate = useNavigate()
  const canManage = can('product', 'approve')
  const [keyword, setKeyword] = useUrlParamState('q', '')
  const [view, setView] = useUrlParamState('view', 'attribute')
  const byGroup = view === 'group'
  const bySection = view === 'section'
  const byTemplate = view === 'template'
  const canAdd = byTemplate ? can('product', 'write') : canManage
  const addLabel = byTemplate ? 'Thêm mẫu' : bySection ? 'Thêm nhóm' : 'Thêm thuộc tính'
  const [sort, setSort] = useState<{ by: string; dir: 'asc' | 'desc' }>({ by: '', dir: 'asc' })
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([keyword, view, sort])
  const [creating, setCreating] = useState(false)
  const startAdd = () => (byTemplate ? navigate(appRoutes.production.attributeTemplateNew) : setCreating(true))
  const list = useAttributes()
  const usage = useAttributeUsage()
  const groupRefs = useItemGroupRefs(byGroup)

  const merged = useMemo(() => {
    if (!list.data) return undefined
    const byId = new Map((usage.data ?? []).map((u) => [u.attribute_id, u]))
    return list.data.map((a): AttributeRow => {
      const used = byId.get(a.id)
      return { ...a, product_count: used?.product_count ?? 0, groups: used?.groups ?? [], top_options: used?.top_options ?? [] }
    })
  }, [list.data, usage.data])
  const rows = useMemo(() => {
    if (!merged) return undefined
    const needle = stripDiacritics(keyword.trim())
    //  Tìm cả theo lựa chọn và phân loại: gõ *PET* ra Chất liệu, gõ *Chai* ra các ô của chai.
    const found = needle
      ? merged.filter((a) => [a.name, ...a.options.map((o) => o.label), ...a.groups.map((g) => g.name)]
          .some((text) => stripDiacritics(text).includes(needle)))
      : merged
    return sortAttributeRows(found, sort.by, sort.dir)
  }, [merged, keyword, sort])
  const groupRows = useMemo(
    () => (merged && !groupRefs.isLoading ? buildAttributeGroupRows(merged, groupRefs.data, keyword) : undefined),
    [merged, groupRefs.data, groupRefs.isLoading, keyword],
  )

  /** Cắt trang SAU khi đã lọc và xếp cả danh sách; tải lại mà danh sách ngắn đi thì lùi về trang cuối còn dòng. */
  const paginate = <T,>(all: T[] | undefined, unitLabel: string) => {
    const total = all?.length ?? 0
    const current = Math.min(page, Math.max(1, Math.ceil(total / pageSize)))
    return {
      rows: all?.slice((current - 1) * pageSize, current * pageSize),
      pagination: { page: current, pageSize, total, unitLabel, onPageChange: setPage, onPageSizeChange: (size: number) => { setPageSize(size); setPage(1) } },
    }
  }

  const search = (
    <SearchField className="md:max-w-md" value={keyword} onChange={setKeyword} aria-label={byTemplate ? 'Tìm mẫu' : 'Tìm thuộc tính'}
      placeholder={byTemplate ? 'Tìm mẫu, phân loại, giá trị…' : byGroup ? 'Tìm phân loại, thuộc tính…' : 'Tìm thuộc tính, lựa chọn, phân loại…'} placeholderShort="Tìm…" />
  )
  const viewToggle = (
    <ToggleGroup type="single" variant="outline" className="shrink-0 max-md:w-full max-md:*:flex-1" aria-label="Cách xem" value={view} onValueChange={(next) => next && setView(next)}>
      <ToggleGroupItem value="attribute">{isMobile ? 'Thuộc tính' : 'Theo thuộc tính'}</ToggleGroupItem>
      <ToggleGroupItem value="group">{isMobile ? 'Phân loại' : 'Theo phân loại'}</ToggleGroupItem>
      <ToggleGroupItem value="section">Nhóm</ToggleGroupItem>
      <ToggleGroupItem value="template">{isMobile ? 'Mẫu' : 'Mẫu có sẵn'}</ToggleGroupItem>
    </ToggleGroup>
  )
  const shared = {
    isError: list.isError,
    onRefresh: () => Promise.all([list.refetch(), usage.refetch()]),
    idColumn: false,
    keepFilterParams: ['view'],
    toolbar: <>{viewToggle}{search}</>,
    mobileToolbar: (
      <div className="space-y-2">
        {viewToggle}
        <div className="flex items-center gap-2">
          {!bySection && search}
          {canAdd && <CrudMobileAddButton label="Thêm" onClick={startAdd} />}
        </div>
      </div>
    ),
  }

  return (
    <PageContainer>
      {isMobile ? (
        <h1 className="sr-only">Thuộc tính sản phẩm</h1>
      ) : (
        <PageHeader
          title="Thuộc tính sản phẩm"
          description={byTemplate
            ? 'Chọn một mẫu khi thêm sản phẩm là điền sẵn phân loại và các ô thuộc tính. Sửa mẫu không đổi mã đã tạo.'
            : bySection ? 'Mỗi nhóm là một thẻ ô nhập ở trang sản phẩm. Nhóm đứng trên hiện trước.'
            : 'Mỗi phân loại có một bộ ô riêng. Mã thuộc phân loại nào thì nhập các ô của phân loại đó ở trang sản phẩm.'}
          actions={canAdd && (
            <Button type="button" size="sm" onClick={startAdd}>
              <Plus className="size-4" />
              {addLabel}
            </Button>
          )}
        />
      )}
      <Card className="p-4 max-md:p-3">
        {bySection ? (
          <>
            <div>{isMobile ? shared.mobileToolbar : viewToggle}</div>
            <AttributeSectionList attributes={list.data} />
          </>
        ) : byTemplate ? (
          <AttributeTemplateTable attributes={list.data} keyword={keyword} paginate={(all) => paginate(all, 'mẫu')}
            keepFilterParams={shared.keepFilterParams} toolbar={shared.toolbar} mobileToolbar={shared.mobileToolbar} />
        ) : byGroup ? (
          <DataTable
            {...shared}
            columns={ATTRIBUTE_GROUP_COLUMNS}
            {...paginate(groupRows, 'phân loại')}
            getRowId={(g) => g.id}
            getRowHref={(g) => appRoutes.production.itemGroupDetail(g.id)}
            onRowClick={(g) => navigate(appRoutes.production.itemGroupDetail(g.id))}
            isLoading={list.isLoading || usage.isLoading || groupRefs.isLoading}
            emptyMessage={keyword.trim() ? `Không có phân loại nào khớp "${keyword.trim()}".` : 'Chưa có phân loại nào.'}
            storageKey="production.attribute-groups"
            mobileCard={(g) => <AttributeGroupListCard group={g} />}
          />
        ) : (
          <DataTable
            {...shared}
            columns={ATTRIBUTE_COLUMNS}
            {...paginate(rows, 'thuộc tính')}
            getRowId={(a) => a.id}
            getRowHref={(a) => appRoutes.production.attributeDetail(a.id)}
            onRowClick={(a) => navigate(appRoutes.production.attributeDetail(a.id))}
            isLoading={list.isLoading}
            emptyMessage={keyword.trim() ? `Không có thuộc tính nào khớp "${keyword.trim()}".` : 'Chưa có thuộc tính nào.'}
            storageKey="production.attributes.v4"
            sortBy={sort.by}
            sortDir={sort.dir}
            onSortChange={(by, dir) => setSort({ by, dir })}
            mobileCard={(a) => <AttributeListCard attribute={a} />}
          />
        )}
      </Card>
      {creating && (bySection
        ? <AttributeSectionDialog section={null} attributes={list.data ?? []} onClose={() => setCreating(false)} />
        : <AttributeCreateDialog onClose={() => setCreating(false)} />)}
    </PageContainer>
  )
}
