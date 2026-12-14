import { Plus, Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { OUTSOURCE_ORDER_STATUS } from '@/shared/constants/statuses'
import { DataTable } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Switch } from '@/shared/ui/switch'
import { buildOutsourceOrderColumns } from '../config/outsource-order-columns'
import { useOutsourceOrders } from '../hooks/use-outsource-orders'
import { useSupplierOptions } from '../hooks/use-supplier-options'

const ALL = 'all'

/**
 * Bảng điều phối lệnh gia công (kế hoạch 261207 P13, *Lệnh sản xuất* của MISA — ở DEGO giao NCC gia công). Mỗi dòng: SL lệnh
 * (kèm số thùng), đã SX, đã nhập kho, hạn sẵn kho, ngày NCC hẹn, số ngày lệch, so dung sai. Lọc theo trạng thái, NCC, chỉ lệnh
 * trễ. Lệnh theo đơn lập từ trang đơn sản xuất; nút ở đây lập lệnh *Khác* (mẫu, R&D, sản xuất bù).
 */
export function OutsourceOrderListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [status, setStatus] = useUrlParamState('status', ALL)
  const [supplierId, setSupplierId] = useUrlParamState('supplier_id', '')
  const [late, setLate] = useUrlParamState('late', '')
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, status, supplierId, late, sortBy, sortDir])
  const { options: supplierOptions } = useSupplierOptions()

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.search = debouncedValue
  if (status !== ALL) params.status = status
  if (supplierId) params.supplier_id = supplierId
  if (late) params.late = 1
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }
  const { data, isLoading, isError } = useOutsourceOrders(params)
  const filtering = Boolean(debouncedValue) || status !== ALL || Boolean(supplierId) || Boolean(late)
  const columns = useMemo(() => buildOutsourceOrderColumns(), [])

  return (
    <PageContainer fill>
      <PageHeader
        title="Lệnh gia công"
        description="Điều phối lệnh giao NCC gia công: vật tư sang kho NCC, gửi đơn, NCC báo có hàng, kiểm chất lượng, nhập kho."
        actions={
          can('outsource_order', 'create') ? (
            <Button onClick={() => navigate(appRoutes.production.outsourceOrderNew)}>
              <Plus className="size-4" />
              Lập lệnh khác
            </Button>
          ) : undefined
        }
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.id}
          onRowClick={(r) => navigate(appRoutes.production.outsourceOrderDetail(r.id))}
          getRowHref={(r) => appRoutes.production.outsourceOrderDetail(r.id)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={filtering ? 'Không có lệnh nào khớp bộ lọc đang chọn.' : 'Chưa có lệnh gia công nào.'}
          storageKey="production.outsource-orders"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'lệnh',
          }}
          toolbar={
            <>
              <div className="relative w-full max-w-xs">
                <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  className="h-9 pl-9 text-xs"
                  placeholder="Tìm mã lệnh, đơn SX, thành phẩm…"
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                />
              </div>
              <Select value={status} onValueChange={setStatus}>
                <SelectTrigger className="h-9 w-48 text-xs" aria-label="Lọc theo trạng thái">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
                  {OUTSOURCE_ORDER_STATUS.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <div className="w-56">
                <SearchSelect
                  value={supplierId}
                  options={supplierOptions}
                  placeholder="Tất cả NCC"
                  searchPlaceholder="Gõ tên NCC…"
                  clearable
                  size="sm"
                  ariaLabel="Lọc theo NCC"
                  onChange={setSupplierId}
                />
              </div>
              <div className="flex items-center gap-2">
                <Switch id="oo-late" checked={Boolean(late)} onCheckedChange={(v) => setLate(v ? '1' : '')} />
                <Label htmlFor="oo-late" className="text-xs font-normal">
                  Chỉ lệnh trễ
                </Label>
              </div>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
