import { useMemo, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { STOCK_DOC_TYPE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { StockReasonDialog } from '../components/stock-reason-dialog'
import { useStockReasons } from '../hooks/use-stock-catalog'
import type { StockReason } from '../types/stock-doc'
import { fromBinLabel, toBinLabel } from '../utils/stock-reason-bins'

const ALL = 'all'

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
          <Badge variant="secondary" title="Loại máy dựa vào: ngăn chỉ xem">
            Hệ thống
          </Badge>
        )}
      </span>
    ),
  },
  { key: 'doc_type', header: 'Loại phiếu', width: 120, cell: (r) => r.doc_type_label },
  {
    key: 'from_bin',
    header: 'Ngăn đi',
    width: 150,
    cell: (r) => <span className={r.from_sub_kind ? undefined : 'text-muted-foreground'}>{fromBinLabel(r)}</span>,
  },
  {
    key: 'to_bin',
    header: 'Ngăn đến',
    width: 180,
    cell: (r) => <span className={r.to_sub_kind ? undefined : 'text-muted-foreground'}>{toBinLabel(r)}</span>,
  },
  {
    key: 'status',
    header: 'Trạng thái',
    width: 120,
    cell: (r) => (r.is_active ? 'Đang dùng' : <Badge variant="outline">Ngừng dùng</Badge>),
  },
]

/**
 * Danh mục Loại nhập xuất (bao-CR-810 plan 261219 mục 11, A1 duyệt 19/12): xem loại nào lấy hàng ở ngăn nào, đưa vào ngăn nào.
 * Không cột Thao tác (luật D16): bấm dòng mở hộp chi tiết; người có `warehouse.write` sửa hai ô ngăn ở đó.
 */
export function StockReasonListPage() {
  const { can } = usePermission()
  const canEdit = can('warehouse', 'write')
  const [docType, setDocType] = useState(ALL)
  const { data, isLoading, isError, error } = useStockReasons(docType === ALL ? undefined : Number(docType))
  const [openId, setOpenId] = useState<number | null>(null)
  const rows = data?.items
  const selected = useMemo(() => rows?.find((r) => r.id === openId) ?? null, [rows, openId])

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Loại nhập xuất"
        description="Mỗi loại lấy hàng ở ngăn nào và đưa vào ngăn nào của cùng kho vật lý. Đổi ngăn chỉ áp cho phiếu lưu sau."
      />
      <Card className="flex min-h-0 flex-1 flex-col gap-3 p-4">
        <div className="flex flex-wrap items-center gap-2">
          <Select value={docType} onValueChange={setDocType}>
            <SelectTrigger className="w-48" aria-label="Lọc theo loại phiếu">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Loại phiếu: Tất cả</SelectItem>
              {STOCK_DOC_TYPE.map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <DataTable
          columns={COLUMNS}
          rows={rows}
          getRowId={(r) => r.id}
          isLoading={isLoading}
          isError={isError}
          errorMessage={isError ? extractErrorMessage(error) : undefined}
          emptyMessage="Chưa có loại nhập xuất nào."
          storageKey="inventory.stock-reasons"
          onRowClick={(r) => setOpenId(r.id)}
          fillHeight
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
