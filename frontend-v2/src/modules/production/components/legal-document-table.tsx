import { MoreHorizontal } from 'lucide-react'
import { useMemo } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { formatDate } from '@/shared/utils/format-date'
import type { LegalDocument } from '../types/legal'
import { ExpiryStateBadge } from './legal-state-badge'

/** Việc người xem được làm trên một giấy (theo quyền `legal_name`); cha truyền xuống, bảng chỉ vẽ nút. */
export interface LegalDocumentActions {
  canWrite: boolean
  canCreate: boolean
  canDelete: boolean
  onEdit: (doc: LegalDocument) => void
  onRenew: (doc: LegalDocument) => void
  onToggleActive: (doc: LegalDocument) => void
  onScan: (doc: LegalDocument) => void
  onDelete: (doc: LegalDocument) => void
}

const validity = (d: LegalDocument) =>
  d.is_perpetual ? 'Vô hạn' : [d.valid_from && formatDate(d.valid_from), d.valid_to && formatDate(d.valid_to)].filter(Boolean).join(' đến ') || 'Chưa có ngày'

function RowMenu({ doc, actions }: { doc: LegalDocument; actions: LegalDocumentActions }) {
  return (
    <div onClick={(e) => e.stopPropagation()}>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button type="button" variant="ghost" size="icon" aria-label={`Thao tác giấy ${doc.doc_no || doc.doc_type_label}`}>
            <MoreHorizontal className="size-4" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuItem onSelect={() => actions.onScan(doc)}>Bản quét</DropdownMenuItem>
          {actions.canWrite && <DropdownMenuItem onSelect={() => actions.onEdit(doc)}>Sửa</DropdownMenuItem>}
          {/*  Gia hạn tạo giấy mới (cần `create`) VÀ ngưng giấy cũ (việc của `write`), bước bản quét cũng cần `write`: backend chỉ đòi `create`
              (nợ BE, xem phase-03), nên giao diện đòi cả hai; chỉ có `create` thì hiện mờ kèm câu giải thích. */}
          {actions.canCreate && doc.is_active && (
            <DropdownMenuItem disabled={!actions.canWrite} onSelect={() => actions.onRenew(doc)}>
              {actions.canWrite ? 'Gia hạn' : 'Gia hạn (cần thêm quyền sửa vì giấy cũ sẽ ngưng)'}
            </DropdownMenuItem>
          )}
          {actions.canWrite && <DropdownMenuItem onSelect={() => actions.onToggleActive(doc)}>{doc.is_active ? 'Ngưng' : 'Dùng lại'}</DropdownMenuItem>}
          {actions.canDelete && (
            <>
              <DropdownMenuSeparator />
              <DropdownMenuItem variant="destructive" onSelect={() => actions.onDelete(doc)}>Xóa</DropdownMenuItem>
            </>
          )}
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  )
}

/**
 * Bảng giấy tờ của MỘT hồ sơ (phase 03 mục 3.6): loại, số, hiệu lực, tình trạng hạn (nhãn do máy chủ tính), nơi gia công; giấy ngưng
 * mờ đi. Bảng nạp đủ mọi giấy của hồ sơ (không phân trang) nên đủ 200 giấy vẫn một bảng. Khổ hẹp thành thẻ.
 */
export function LegalDocumentTable({ documents, actions, highlightId }: { documents: LegalDocument[]; actions: LegalDocumentActions; highlightId?: number | null }) {
  const columns = useMemo<DataTableColumn<LegalDocument>[]>(
    () => [
      { key: 'doc_type', header: 'Loại giấy', width: 170, wrap: true, hideable: false, cell: (d) => d.doc_type_label },
      { key: 'doc_no', header: 'Số giấy', width: 130, wrap: true, cell: (d) => d.doc_no },
      { key: 'validity', header: 'Hiệu lực', width: 190, wrap: true, cell: (d) => validity(d) },
      { key: 'state', header: 'Tình trạng', width: 130, cell: (d) => (d.is_active ? <ExpiryStateBadge state={d.state} label={d.state_label} /> : <span className="text-xs text-muted-foreground">Ngưng</span>) },
      { key: 'supplier', header: 'Nơi gia công', width: 140, wrap: true, cell: (d) => d.supplier_name || (d.supplier_id ? `#${d.supplier_id}` : '') },
      { key: 'note', header: 'Ghi chú', width: 160, wrap: true, cell: (d) => (d.is_renewing && d.renewal_note ? `Gia hạn: ${d.renewal_note}` : d.note) },
      { key: 'actions', header: 'Thao tác', width: 90, hideable: false, cell: (d) => <RowMenu doc={d} actions={actions} /> },
    ],
    [actions],
  )
  return (
    <DataTable
      columns={columns}
      rows={documents}
      getRowId={(d) => d.id}
      idColumn={false}
      emptyMessage="Hồ sơ chưa có giấy tờ nào."
      rowClassName={(d) => (d.id === highlightId ? 'bg-amber-200/70 dark:bg-amber-500/25' : d.is_active ? undefined : 'opacity-60')}
      mobileCard={(d) => (
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0 space-y-1">
            <div className="font-medium">{d.doc_type_label}{d.doc_no ? ` · ${d.doc_no}` : ''}</div>
            <div className="text-xs text-muted-foreground">{validity(d)}</div>
            {d.is_active ? <ExpiryStateBadge state={d.state} label={d.state_label} /> : <span className="text-xs text-muted-foreground">Ngưng</span>}
          </div>
          <RowMenu doc={d} actions={actions} />
        </div>
      )}
    />
  )
}
