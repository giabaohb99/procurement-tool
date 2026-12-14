import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { labelOf, WAREHOUSE_TYPE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { SiteFormDialog } from '../components/site-form-dialog'
import { SubWarehouseBadges } from '../components/sub-warehouse-badges'
import { SubKindBadge } from '../components/sub-kind-badge'
import { useWarehouseTree } from '../hooks/use-warehouse-sites'
import type { WarehouseSite } from '../types/warehouse-site'
import {
  ALL_FILTER,
  buildWarehouseListRows,
  isFilteringWarehouses,
  listProvinces,
  STATUS_ACTIVE,
  STATUS_INACTIVE,
  SYSTEM_KIND_FILTER,
  type WarehouseListFilters,
  type WarehouseListRow,
} from '../utils/warehouse-tree-rows'

/** Ba loại địa điểm người dùng tạo được; nhãn lấy từ bộ mã `WAREHOUSE_TYPE`, không gõ tay. */
const SITE_KIND_CODES = [WAREHOUSE_TYPE_CODE.COMPANY, WAREHOUSE_TYPE_CODE.PROCESSOR, WAREHOUSE_TYPE_CODE.TRADING]
const FILTER_KEYS = ['kind', 'company_id', 'province', 'status', 'short']

/** Câu xám dưới nhãn kho con của dòng kho hệ thống (tệp 05 mục 4.1: kho hệ thống có một câu giải thích). */
function getSystemSiteNote(site: WarehouseSite): string {
  return site.kind === 'port'
    ? 'Hàng nhập khẩu đang chờ thông quan hoặc đã về cảng, chưa về kho vật lý.'
    : 'Hàng trên phiếu chuyển giữa hai kho vật lý, đã gửi đi mà chưa nhận.'
}

function getSiteKindLabel(site: WarehouseSite): string {
  return site.warehouse_type_label || labelOf(WAREHOUSE_TYPE, String(site.warehouse_type))
}

/**
 * Màn 1 Danh mục kho (bao-CR-810, bản phác 9). Kho tổng ghim đầu, các kho vật lý theo bộ lọc, hai kho hệ thống ghim cuối.
 * Mỗi kho vật lý bày nhãn các kho con (mỗi kho con là một cột tồn của kho đó). Dữ liệu nạp trọn từ `warehouse-tree`, lọc tại
 * chỗ; bộ lọc nằm trên đường dẫn để tải lại, gửi link vẫn giữ.
 */
export function WarehouseSiteListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const canCreate = can('warehouse', 'create')
  const canWrite = can('warehouse', 'write')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [kind, setKind] = useUrlParamState('kind', ALL_FILTER)
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL_FILTER)
  const [province, setProvince] = useUrlParamState('province', ALL_FILTER)
  const [status, setStatus] = useUrlParamState('status', STATUS_ACTIVE)
  const [short, setShort] = useUrlParamState('short', '')
  const clearUrlParams = useClearUrlParams()

  const [dialog, setDialog] = useState<{ open: boolean; site: WarehouseSite | null }>({ open: false, site: null })

  const { data: tree, isLoading, isError, refetch } = useWarehouseTree()

  const filters: WarehouseListFilters = {
    q: debouncedValue,
    kind,
    companyId,
    province,
    status,
    shortOnly: short === '1',
  }
  const rows = buildWarehouseListRows(tree, filters)
  const siteCount = rows.filter((row) => row.kind === 'site').length
  const filtering = isFilteringWarehouses(filters)

  const companies = useMemo(() => {
    const seen = new Map<string, string>()
    for (const site of tree?.sites ?? []) {
      if (site.company_id) seen.set(String(site.company_id), site.company_name || `Công ty ${site.company_id}`)
    }
    return [...seen.entries()].sort((a, b) => a[1].localeCompare(b[1], 'vi'))
  }, [tree])
  const provinces = useMemo(() => listProvinces(tree), [tree])

  const columns = useMemo<DataTableColumn<WarehouseListRow>[]>(
    () => [
      {
        key: 'name',
        header: 'Kho',
        width: 260,
        hideable: false,
        defaultPinned: true,
        wrap: true,
        cell: (row) => {
          const item = row.kind === 'total' ? row.total : row.site
          const alias = item.alias?.trim()
          return (
            <span className="flex min-w-0 flex-col">
              <span>
                <span className="font-semibold">{item.code}</span> {item.name}
              </span>
              {/* Mã liên kết có khi là tên pháp lý rất dài: cắt một dòng, rê chuột xem đủ (A1 soát màn 1, 14/12). */}
              {alias && (
                <span className="truncate text-xs text-muted-foreground" title={alias}>
                  {alias}
                </span>
              )}
            </span>
          )
        },
      },
      {
        key: 'site_kind',
        header: 'Loại địa điểm',
        width: 150,
        cell: (row) => {
          if (row.kind === 'total') return <SubKindBadge kind="total" long />
          if (row.kind === 'system') return <SubKindBadge kind="system">Hệ thống</SubKindBadge>
          return getSiteKindLabel(row.site)
        },
      },
      {
        key: 'company',
        header: 'Công ty',
        width: 160,
        wrap: true,
        cell: (row) => (row.kind === 'site' ? row.site.company_name : 'Tất cả'),
      },
      {
        key: 'subs',
        header: 'Kho con (cột tồn)',
        width: 460,
        wrap: true,
        cell: (row) =>
          row.kind === 'total' ? (
            <span className="text-muted-foreground">
              = mọi kho vật lý + Kho cảng + hàng đang vận chuyển, trừ kho con Hủy và Giữ hộ
            </span>
          ) : row.kind === 'system' ? (
            <span className="flex flex-col gap-1">
              <SubWarehouseBadges site={row.site} />
              <span className="text-xs text-muted-foreground">{getSystemSiteNote(row.site)}</span>
            </span>
          ) : (
            <SubWarehouseBadges site={row.site} />
          ),
      },
      {
        key: 'stocked',
        header: 'Mã còn hàng',
        width: 110,
        align: 'right',
        cell: (row) => {
          const value = row.kind === 'total' ? row.total.item_count : row.site.item_count
          //  Thiếu `stock.read` thì máy chủ trả `null`: để trống, không ghi 0.
          return <span className="tabular-nums">{value == null ? '' : formatQuantity(value)}</span>
        },
      },
      {
        key: 'short',
        header: 'Mã thiếu',
        width: 100,
        align: 'right',
        cell: (row) => {
          //  Kho hệ thống không đặt mức tối thiểu: bày gạch, không bày 0 (0 đọc ra *không thiếu*).
          if (row.kind === 'system') return <span className="text-muted-foreground">-</span>
          const value = row.kind === 'total' ? row.total.short_count : row.site.short_count
          if (value == null) return null
          return <span className={cn('tabular-nums', value > 0 && 'font-semibold text-destructive')}>{formatQuantity(value)}</span>
        },
      },
      {
        key: 'actions',
        header: 'Thao tác',
        width: 140,
        hideable: false,
        cell: (row) => (
          <div className="flex gap-1.5">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={(event) => {
                event.stopPropagation()
                navigate(row.kind === 'total' ? appRoutes.inventory.totalStock : appRoutes.inventory.warehouseDetail(row.site.id))
              }}
            >
              Xem
            </Button>
            {row.kind === 'site' && canWrite && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={(event) => {
                  event.stopPropagation()
                  setDialog({ open: true, site: row.site })
                }}
              >
                Sửa
              </Button>
            )}
          </div>
        ),
      },
    ],
    [canWrite, navigate],
  )

  const rowHref = (row: WarehouseListRow) =>
    row.kind === 'total' ? appRoutes.inventory.totalStock : appRoutes.inventory.warehouseDetail(row.site.id)

  const selectClass = 'h-9 w-full text-xs md:w-44'
  const kindSelect = (
    <Select value={kind} onValueChange={setKind}>
      <SelectTrigger className={selectClass} aria-label="Loại địa điểm">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL_FILTER}>Loại địa điểm: Tất cả</SelectItem>
        {SITE_KIND_CODES.map((code) => (
          <SelectItem key={code} value={String(code)}>
            {labelOf(WAREHOUSE_TYPE, String(code))}
          </SelectItem>
        ))}
        <SelectItem value={SYSTEM_KIND_FILTER}>Kho hệ thống</SelectItem>
      </SelectContent>
    </Select>
  )
  const companySelect = (
    <Select value={companyId} onValueChange={setCompanyId}>
      <SelectTrigger className={selectClass} aria-label="Công ty">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL_FILTER}>Công ty: Tất cả</SelectItem>
        {companies.map(([id, name]) => (
          <SelectItem key={id} value={id}>
            {name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
  const provinceSelect = (
    <Select value={province} onValueChange={setProvince}>
      <SelectTrigger className={selectClass} aria-label="Tỉnh / thành">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL_FILTER}>Tỉnh / thành: Tất cả</SelectItem>
        {provinces.map((name) => (
          <SelectItem key={name} value={name}>
            {name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
  const statusSelect = (
    <Select value={status} onValueChange={setStatus}>
      <SelectTrigger className={selectClass} aria-label="Trạng thái">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={STATUS_ACTIVE}>Đang dùng</SelectItem>
        <SelectItem value={STATUS_INACTIVE}>Ngừng dùng</SelectItem>
        <SelectItem value={ALL_FILTER}>Mọi trạng thái</SelectItem>
      </SelectContent>
    </Select>
  )
  const shortCheck = (
    <label className="flex h-9 items-center gap-2 rounded-md border px-2.5 text-xs">
      <Checkbox checked={short === '1'} onCheckedChange={(on) => setShort(on === true ? '1' : '')} />
      Chỉ kho có mã thiếu
    </label>
  )
  const activeCount =
    [kind, companyId, province].filter((value) => value !== ALL_FILTER).length +
    (status !== STATUS_ACTIVE ? 1 : 0) +
    (short === '1' ? 1 : 0)

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Danh mục kho"
        actions={
          canCreate ? (
            <Button type="button" onClick={() => setDialog({ open: true, site: null })}>
              <Plus className="size-4" />
              Thêm kho
            </Button>
          ) : undefined
        }
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={rows}
          getRowId={(row) => row.id}
          isLoading={isLoading}
          isError={isError}
          errorMessage="Không tải được danh mục kho."
          emptyMessage={filtering ? 'Không có kho nào khớp bộ lọc.' : 'Chưa có kho nào.'}
          storageKey="inventory.warehouse-tree"
          onRowClick={(row) => navigate(rowHref(row))}
          getRowHref={rowHref}
          rowClassName={(row) => (row.kind === 'total' ? 'odd:bg-indigo-50 even:bg-indigo-50 dark:odd:bg-indigo-950 dark:even:bg-indigo-950' : undefined)}
          filtersActive={filtering}
          onResetFilters={() => {
            setKeyword('')
            clearUrlParams(FILTER_KEYS)
          }}
          toolbar={
            <>
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm mã, tên, mã liên kết, địa chỉ…"
                placeholderShort="Tìm kho…"
                aria-label="Tìm kho"
                className="md:max-w-xs md:min-w-56"
              />
              <div className="hidden md:contents">
                {kindSelect}
                {companySelect}
                {provinceSelect}
                {statusSelect}
                {shortCheck}
              </div>
              <QuickFilterSheet iconOnly activeCount={activeCount} onClearAll={() => clearUrlParams(FILTER_KEYS)}>
                <QuickFilterField label="Loại địa điểm">{kindSelect}</QuickFilterField>
                <QuickFilterField label="Công ty">{companySelect}</QuickFilterField>
                <QuickFilterField label="Tỉnh / thành">{provinceSelect}</QuickFilterField>
                <QuickFilterField label="Trạng thái">{statusSelect}</QuickFilterField>
                {shortCheck}
              </QuickFilterSheet>
              <span className="text-xs text-muted-foreground">{siteCount} kho vật lý</span>
              {isError && (
                <Button type="button" variant="outline" size="sm" onClick={() => void refetch()}>
                  Thử lại
                </Button>
              )}
            </>
          }
        />
        <p className="mt-3 text-xs text-muted-foreground">
          Mỗi kho vật lý tự đặt các kho con của mình; mỗi kho con là một cột trong bảng tồn của kho đó. Loại của kho con quyết
          định có tính vào kho tổng hay không. Hai kho hệ thống <i>Kho cảng</i> và <i>Đang vận chuyển</i> do máy tạo, đều tính
          vào kho tổng.
        </p>
      </Card>
      <SiteFormDialog
        open={dialog.open}
        site={dialog.site}
        onOpenChange={(open) => setDialog((current) => ({ ...current, open }))}
        onSaved={(saved) => {
          if (!dialog.site) navigate(appRoutes.inventory.warehouseDetail(saved.id))
        }}
      />
    </PageContainer>
  )
}
