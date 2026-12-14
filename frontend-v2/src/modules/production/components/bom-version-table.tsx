import { useMemo } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { cn } from '@/shared/utils/cn'
import type { BomSummary } from '../types/bom'
import { BomDecimalCell } from './bom-decimal-cell'
import { BomStatusBadge } from './bom-status-badge'

interface BomVersionTableProps {
  boms: BomSummary[] | undefined
  selectedId: number | null
  onSelect: (id: number) => void
  isLoading: boolean
  isError: boolean
  onRefresh: () => void
}

const NO_PROCESSOR = 'Dùng chung'

function validRange(b: BomSummary): string {
  if (!b.valid_from && !b.valid_to) return ''
  return `${b.valid_from ? formatDate(b.valid_from) : '…'} – ${b.valid_to ? formatDate(b.valid_to) : ''}`
}

/** Các bản định mức của một mã (mới nhất trên cùng). Bấm dòng để mở bản đó ở khối chi tiết bên dưới. */
export function BomVersionTable({ boms, selectedId, onSelect, isLoading, isError, onRefresh }: BomVersionTableProps) {
  const columns = useMemo<DataTableColumn<BomSummary>[]>(
    () => [
      {
        key: 'version_no',
        header: 'Bản',
        width: 70,
        hideable: false,
        cell: (b) => <span className={cn('tabular-nums', b.id === selectedId && 'font-semibold')}>{b.version_no}{b.id === selectedId ? ' ▸' : ''}</span>,
      },
      { key: 'code', header: 'Mã bản', width: 180, cell: (b) => b.code },
      { key: 'status', header: 'Trạng thái', width: 120, cell: (b) => <BomStatusBadge status={b.status} label={b.status_label} /> },
      { key: 'is_default', header: 'Mặc định', width: 90, cell: (b) => (b.is_default ? 'có' : <span>—</span>) },
      { key: 'processor', header: 'Nơi làm', width: 130, cell: (b) => b.processor_name || NO_PROCESSOR },
      { key: 'purpose', header: 'Mục đích', width: 100, cell: (b) => b.purpose_label },
      { key: 'carton_qty', header: 'Thùng', width: 80, align: 'right', cell: (b) => <BomDecimalCell value={b.carton_qty} /> },
      { key: 'line_count', header: 'Dòng', width: 70, align: 'right', cell: (b) => <span className="tabular-nums">{b.line_count}</span> },
      {
        key: 'unnamed',
        header: 'Chưa mã',
        width: 90,
        align: 'right',
        cell: (b) => <span className={cn('tabular-nums', b.unnamed_line_count > 0 && 'font-medium text-warning')}>{b.unnamed_line_count}</span>,
      },
      { key: 'valid', header: 'Hiệu lực', width: 160, cell: (b) => validRange(b) || <span>—</span> },
    ],
    [selectedId],
  )

  return (
    <DataTable
      columns={columns}
      rows={boms}
      getRowId={(b) => b.id}
      idColumn={false}
      isLoading={isLoading}
      isError={isError}
      errorMessage="Không tải được các bản định mức."
      emptyMessage="Mã này chưa có bản định mức nào."
      storageKey="production.bom-versions"
      onRowClick={(b) => onSelect(b.id)}
      onRefresh={onRefresh}
      mobileCard={(b) => (
        <div className={cn('space-y-1 text-sm', b.id === selectedId && 'font-semibold')}>
          <div className="flex items-center justify-between gap-2">
            <span>
              Bản {b.version_no} · {b.code}
            </span>
            <BomStatusBadge status={b.status} label={b.status_label} />
          </div>
          <p className="text-xs font-normal text-muted-foreground">
            {b.is_default ? 'Mặc định · ' : ''}
            {b.processor_name || NO_PROCESSOR} · {b.purpose_label} · {b.line_count} dòng
          </p>
        </div>
      )}
    />
  )
}
