import { useMemo } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import type { AllowedProcessorRow, AllowedProcessorSortKey } from '../types/allowed-processor'
import { markGroupStarts, type AllowedRow } from '../utils/allowed-processor-rows'
import { ExpiryStateBadge } from './legal-state-badge'
import { CardField, CardFields } from './product-card-fields'

const dash = <span className="text-muted-foreground">—</span>

function LegalNameLink({ row, canOpen }: { row: AllowedProcessorRow; canOpen: boolean }) {
  const text = <span className="font-medium">{row.legal_name}</span>
  return canOpen ? <Link to={appRoutes.production.legalNameDetail(row.legal_name_id)} className="text-primary hover:underline">{text}</Link> : text
}

function RecordLink({ row, canOpen }: { row: AllowedProcessorRow; canOpen: boolean }) {
  return canOpen
    ? <Link to={`${appRoutes.production.legalNameDetail(row.legal_name_id)}#record-${row.record_id}`} className="text-primary hover:underline">{row.record_no}</Link>
    : <span>{row.record_no}</span>
}

interface Props {
  rows: AllowedProcessorRow[] | undefined
  by: AllowedProcessorSortKey
  sortDir: 'asc' | 'desc'
  onSortChange: (by: string, dir: 'asc' | 'desc') => void
  isLoading: boolean
  isError: boolean
  onRefresh: () => void
  filtersActive: boolean
  onResetFilters: () => void
  pagination: React.ComponentProps<typeof DataTable<AllowedRow>>['pagination']
}

/** Bảng ma trận B12 (chỉ đọc) và thẻ ở khổ điện thoại. Nơi gia công và tên pháp lý xếp tại máy chủ; bấm tiêu đề ba cột này để đổi cách gom. */
export function AllowedProcessorTable({ rows, by, sortDir, onSortChange, isLoading, isError, onRefresh, filtersActive, onResetFilters, pagination }: Props) {
  const { can } = usePermission()
  const canOpen = can('legal_name', 'read')
  const data = useMemo(() => (rows ? markGroupStarts(rows, by) : undefined), [rows, by])
  const columns = useMemo<DataTableColumn<AllowedRow>[]>(() => {
    const processor: DataTableColumn<AllowedRow> = {
      key: 'processor_name', header: 'Nơi gia công', width: 240, wrap: true, sortable: true, hideable: false,
      cell: (r) => (r.showGroup ? <span><span className="font-medium">{r.processor_name}</span><span className="block font-mono text-xs text-muted-foreground">{r.processor_code}</span></span> : null),
    }
    const legal: DataTableColumn<AllowedRow> = {
      key: 'legal_name', header: 'Tên pháp lý', width: 280, wrap: true, sortable: true, hideable: false,
      cell: (r) => (r.showGroup ? <LegalNameLink row={r} canOpen={canOpen} /> : null),
    }
    //  Cột không phải nhóm luôn hiện đủ ở mọi dòng (nơi gia công ở chế độ gom theo tên thì lặp tên thật, không để ô trống).
    const processorFull: DataTableColumn<AllowedRow> = { ...processor, cell: (r) => <span className="font-medium">{r.processor_name}</span> }
    const legalFull: DataTableColumn<AllowedRow> = { ...legal, cell: (r) => <LegalNameLink row={r} canOpen={canOpen} /> }
    const lead = by === 'legal_name' ? [legal, processorFull] : [processor, legalFull]
    return [
      ...lead,
      { key: 'record_no', header: 'Hồ sơ số', width: 130, sortable: true, cell: (r) => <RecordLink row={r} canOpen={canOpen} /> },
      { key: 'relation_label', header: 'Quan hệ', width: 130, cell: (r) => r.relation_label || dash },
      { key: 'expiry_label', header: 'Tình trạng hạn', width: 150, cell: (r) => <ExpiryStateBadge state={r.expiry_state} label={r.expiry_label} /> },
      { key: 'note', header: 'Ghi chú', width: 260, wrap: true, cell: (r) => r.note || dash },
    ]
  }, [by, canOpen])

  return (
    <DataTable
      columns={columns}
      rows={data}
      getRowId={(r) => r.scope_id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      onRefresh={onRefresh}
      sortBy={by}
      sortDir={sortDir}
      onSortChange={onSortChange}
      storageKey="production.allowed-processors"
      filtersActive={filtersActive}
      onResetFilters={onResetFilters}
      emptyMessage={filtersActive ? 'Không có nơi gia công nào khớp bộ lọc.' : 'Chưa có nơi gia công nào được gắn với hồ sơ pháp lý.'}
      mobileCard={(r) => (
        <div className="space-y-2">
          <div className="flex items-start justify-between gap-2">
            <div className="min-w-0">
              <p className="break-words text-[15px] font-semibold leading-snug">{r.processor_name}</p>
              <p className="break-words text-sm"><LegalNameLink row={r} canOpen={canOpen} /></p>
            </div>
            <ExpiryStateBadge state={r.expiry_state} label={r.expiry_label} />
          </div>
          <CardFields className="rounded-md bg-muted/40 px-2.5 py-2">
            <CardField label="Hồ sơ số"><RecordLink row={r} canOpen={canOpen} /></CardField>
            <CardField label="Quan hệ">{r.relation_label}</CardField>
            <CardField label="Ghi chú" wide>{r.note}</CardField>
          </CardFields>
        </div>
      )}
      pagination={pagination}
    />
  )
}
