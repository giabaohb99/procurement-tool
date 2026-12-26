import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import type { AllowedProcessorRow, AllowedProcessorSortKey } from '../types/allowed-processor'
import { markGroupStarts, type AllowedRow } from '../utils/allowed-processor-rows'
import { AllowedProcessorCard } from './allowed-processor-card'
import { AllowedProcessorRecordSheet } from './allowed-processor-record-sheet'
import { ExpiryStateBadge, LegalStoppedBadge } from './legal-state-badge'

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
  /** Hàng lọc của màn, bảng vẽ chung một dải với nhóm nút Xóa lọc / Tải lại / Cột. */
  toolbar?: React.ReactNode
  /** Thanh công cụ riêng của khổ điện thoại, thay hẳn `toolbar`. */
  mobileToolbar?: React.ReactNode
  pagination: React.ComponentProps<typeof DataTable<AllowedRow>>['pagination']
}

/** Bảng ma trận B12 và thẻ ở khổ điện thoại. Nơi gia công và tên pháp lý xếp tại máy chủ; bấm tiêu đề ba cột này để đổi cách gom, bấm một dòng để xem chi tiết hồ sơ. */
export function AllowedProcessorTable({ rows, by, sortDir, onSortChange, isLoading, isError, onRefresh, filtersActive, onResetFilters, toolbar, mobileToolbar, pagination }: Props) {
  const { can } = usePermission()
  const canOpen = can('legal_name', 'read')
  //  Điện thoại: thẻ đã là đường dẫn tới hồ sơ, không bọc thêm nút bấm bên ngoài.
  const isMobile = useIsMobile()
  const [opened, setOpened] = useState<AllowedRow | null>(null)
  const data = useMemo(() => (rows ? markGroupStarts(rows, by) : undefined), [rows, by])
  const columns = useMemo<DataTableColumn<AllowedRow>[]>(() => {
    const processor: DataTableColumn<AllowedRow> = {
      key: 'processor_name', header: 'Nơi gia công', width: 205, wrap: true, sortable: true, hideable: false,
      cell: (r) => (r.showGroup ? <span><span className="font-medium">{r.processor_name}</span><span className="block font-mono text-xs text-muted-foreground">{r.processor_code}</span></span> : null),
    }
    const legal: DataTableColumn<AllowedRow> = {
      key: 'legal_name', header: 'Tên pháp lý', width: 220, wrap: true, sortable: true, hideable: false,
      cell: (r) => (r.showGroup ? <LegalNameLink row={r} canOpen={canOpen} /> : null),
    }
    //  Cột không phải nhóm luôn hiện đủ ở mọi dòng (nơi gia công ở chế độ gom theo tên thì lặp tên thật, không để ô trống).
    const processorFull: DataTableColumn<AllowedRow> = { ...processor, cell: (r) => <span className="font-medium">{r.processor_name}</span> }
    const legalFull: DataTableColumn<AllowedRow> = { ...legal, cell: (r) => <LegalNameLink row={r} canOpen={canOpen} /> }
    const lead = by === 'legal_name' ? [legal, processorFull] : [processor, legalFull]
    return [
      ...lead,
      { key: 'record_no', header: 'Hồ sơ số', width: 105, sortable: true, cell: (r) => <RecordLink row={r} canOpen={canOpen} /> },
      { key: 'relation_label', header: 'Quan hệ', width: 95, cell: (r) => r.relation_label || dash },
      { key: 'expiry_label', header: 'Giấy tờ', width: 170, cell: (r) => <span className="flex flex-wrap gap-1"><ExpiryStateBadge state={r.expiry_state} label={r.expiry_label} /><LegalStoppedBadge status={r.biz_status} label={r.biz_status_label} /></span> },
      { key: 'note', header: 'Ghi chú', width: 142, wrap: true, cell: (r) => r.note || dash },
    ]
  }, [by, canOpen])

  return (
    <>
    <DataTable
      toolbar={toolbar}
      toolbarClassName="gap-2"
      columns={columns}
      rows={data}
      getRowId={(r) => r.scope_id}
      idColumn={false}
      onRowClick={canOpen && !isMobile ? setOpened : undefined}
      rowKeyboardOpen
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
      mobileToolbar={mobileToolbar}
      mobileCard={(r) => <AllowedProcessorCard row={r} by={by} canOpen={canOpen} />}
      pagination={pagination}
    />
    {opened && <AllowedProcessorRecordSheet row={opened} onClose={() => setOpened(null)} />}
    </>
  )
}
