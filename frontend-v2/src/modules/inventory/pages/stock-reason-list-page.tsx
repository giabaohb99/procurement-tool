import { useMemo, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { helpCenterBase } from '@/modules/inventory/config/help-articles'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { STOCK_DOC_TYPE } from '@/shared/constants/statuses'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Badge } from '@/shared/ui/badge'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { QuickFilterField, QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { StockReasonDialog } from '../components/stock-reason-dialog'
import { StockReasonFlow } from '../components/stock-reason-flow'
import { useStockReasons } from '../hooks/use-stock-catalog'
import type { StockReason } from '../types/stock-doc'
import {
  filterStockReasons,
  isFilteringStockReasons,
  REASON_FILTER_ALL as ALL,
  REASON_LOCK_EDITABLE,
  REASON_LOCK_SYSTEM,
  REASON_STATUS_ACTIVE,
  REASON_STATUS_INACTIVE,
} from '../utils/stock-reason-filter'

const FILTER_KEYS = ['doc_type', 'status', 'lock']
const selectClass = 'w-full md:w-44'

const COLUMNS: DataTableColumn<StockReason>[] = [
  { key: 'code', header: 'Mã', width: 140, hideable: false, cell: (r) => <span className="font-medium">{r.code}</span> },
  {
    key: 'name',
    header: 'Tên',
    width: 240,
    wrap: true,
    cell: (r) => (
      <span className="inline-flex flex-wrap items-center gap-1.5">
        {r.name}
        {r.bins_locked && (
          <Badge className={TONE_CLASS.progress} title="Loại máy dựa vào: chỉ xem">
            Hệ thống
          </Badge>
        )}
      </span>
    ),
  },
  { key: 'doc_type', header: 'Loại phiếu', width: 120, cell: (r) => r.doc_type_label },
  {
    key: 'flow',
    header: 'Hàng đi thế nào',
    width: 300,
    wrap: true,
    cell: (r) => <StockReasonFlow reason={r} />,
  },
  {
    key: 'status',
    header: 'Trạng thái',
    width: 120,
    //  Hai trạng thái phải khác màu hẳn (chủ dự án báo 19/12: chữ trơn cạnh nhãn viền mờ nhìn như nhau).
    cell: (r) =>
      r.is_active ? (
        <Badge className={TONE_CLASS.done}>Đang dùng</Badge>
      ) : (
        <Badge className={TONE_CLASS.neutral}>Ngừng dùng</Badge>
      ),
  },
]

/**
 * Danh mục Loại nhập xuất (bao-CR-810 plan 261219 mục 11, A1 duyệt 19/12): xem loại nào lấy hàng ở ngăn nào, đưa vào ngăn nào.
 * Không cột Thao tác (luật D16): bấm dòng mở hộp chi tiết; người có `warehouse.write` sửa ngăn, tên, mô tả và ngừng dùng ở đó
 * (loại hệ thống chỉ xem). Không xóa thật, không thêm loại mới ở đây.
 */
export function StockReasonListPage() {
  const { can } = usePermission()
  const canEdit = can('warehouse', 'write')
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [docType, setDocType] = useUrlParamState('doc_type', ALL)
  const [status, setStatus] = useUrlParamState('status', ALL)
  const [lock, setLock] = useUrlParamState('lock', ALL)
  const clearUrlParams = useClearUrlParams()
  const { data, isLoading, isError, error } = useStockReasons(docType === ALL ? undefined : Number(docType))
  const [openId, setOpenId] = useState<number | null>(null)
  const filters = { q: debouncedValue, status, lock }
  const rows = filterStockReasons(data?.items, filters)
  const filtering = isFilteringStockReasons(filters, docType)
  const selected = useMemo(() => data?.items.find((r) => r.id === openId) ?? null, [data, openId])

  const docTypeSelect = (
    <Select value={docType} onValueChange={setDocType}>
      <SelectTrigger className={selectClass} aria-label="Lọc theo loại phiếu">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Loại phiếu: Tất cả</SelectItem>
        {STOCK_DOC_TYPE.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            Loại phiếu: {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
  const statusSelect = (
    <Select value={status} onValueChange={setStatus}>
      <SelectTrigger className={selectClass} aria-label="Lọc theo trạng thái">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Trạng thái: Tất cả</SelectItem>
        <SelectItem value={REASON_STATUS_ACTIVE}>Trạng thái: Đang dùng</SelectItem>
        <SelectItem value={REASON_STATUS_INACTIVE}>Trạng thái: Ngừng dùng</SelectItem>
      </SelectContent>
    </Select>
  )
  const lockSelect = (
    <Select value={lock} onValueChange={setLock}>
      <SelectTrigger className={selectClass} aria-label="Lọc theo loại hệ thống">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>Đổi ngăn: Tất cả</SelectItem>
        <SelectItem value={REASON_LOCK_SYSTEM}>Đổi ngăn: Hệ thống, khóa</SelectItem>
        <SelectItem value={REASON_LOCK_EDITABLE}>Đổi ngăn: Sửa được</SelectItem>
      </SelectContent>
    </Select>
  )
  const activeCount = [docType, status, lock].filter((value) => value !== ALL).length

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Loại nhập xuất"
        description="Mỗi loại lấy hàng ở ngăn nào và đưa vào ngăn nào của cùng kho vật lý. Đổi ngăn chỉ áp cho phiếu lưu sau."
        actions={helpCenterBase() ? <HelpArticleButton article="stockReason" /> : undefined}
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          columns={COLUMNS}
          rows={rows}
          getRowId={(r) => r.id}
          isLoading={isLoading}
          isError={isError}
          errorMessage={isError ? extractErrorMessage(error) : undefined}
          emptyMessage={filtering ? 'Không có loại nào khớp bộ lọc.' : 'Chưa có loại nhập xuất nào.'}
          storageKey="inventory.stock-reasons"
          onRowClick={(r) => setOpenId(r.id)}
          fillHeight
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
                placeholder="Tìm mã, tên loại…"
                placeholderShort="Tìm loại…"
                aria-label="Tìm loại nhập xuất"
                className="md:max-w-xs md:min-w-56"
              />
              <div className="hidden md:contents">
                {docTypeSelect}
                {statusSelect}
                {lockSelect}
              </div>
              <QuickFilterSheet iconOnly activeCount={activeCount} onClearAll={() => clearUrlParams(FILTER_KEYS)}>
                <QuickFilterField label="Loại phiếu">{docTypeSelect}</QuickFilterField>
                <QuickFilterField label="Trạng thái">{statusSelect}</QuickFilterField>
                <QuickFilterField label="Đổi ngăn">{lockSelect}</QuickFilterField>
              </QuickFilterSheet>
              <span className="text-xs text-muted-foreground">{rows.length} loại</span>
            </>
          }
        />
      </Card>
      {selected && (
        <StockReasonDialog
          key={selected.id}
          open
          onOpenChange={(value) => !value && setOpenId(null)}
          reason={selected}
          canEdit={canEdit}
        />
      )}
    </PageContainer>
  )
}
