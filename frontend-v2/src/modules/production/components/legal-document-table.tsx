import { MoreHorizontal } from 'lucide-react'
import { useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { DataTablePagination } from '@/shared/data-table/data-table-pagination'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { cn } from '@/shared/utils/cn'
import { useClientPagination } from '../hooks/use-client-pagination'
import type { LegalDocument } from '../types/legal'
import { stateDaysClass } from '../utils/expiry-display'
import { daysUntil, todayInVietnam, validityDaysText, validityRange } from '../utils/legal-validity'
import { canSeeProcessors } from '../utils/processor-visibility'
import { ExpiryStateBadge, LegalBlank } from './legal-state-badge'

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

/**
 * Ô *Hiệu lực*: khoảng ngày, dưới là dòng đếm ngược nhỏ tính tại giao diện theo ngày Việt Nam. Dòng đếm chỉ để đọc nhanh:
 * MÀU của nó và nhãn *Tình trạng* vẫn theo `state` máy chủ trả (ngưỡng sắp hết hạn nằm ở cấu hình máy chủ, giao diện không tự suy).
 * Giấy ngưng không đếm (không còn được nhắc hạn).
 */
function Validity({ doc, today }: { doc: LegalDocument; today: string }) {
  const days = doc.is_perpetual || !doc.is_active ? null : daysUntil(doc.valid_to, today)
  return (
    <div className="min-w-0 max-md:flex max-md:flex-wrap max-md:gap-x-1.5">
      <div className="tabular-nums">{validityRange(doc)}</div>
      {days !== null && <div className={cn('text-xs text-muted-foreground', stateDaysClass(days, doc.state))}>{validityDaysText(days)}</div>}
    </div>
  )
}

const noteOf = (d: LegalDocument) => (d.is_renewing && d.renewal_note ? `Gia hạn: ${d.renewal_note}` : d.note)
const supplierOf = (d: LegalDocument) => d.supplier_name || (d.supplier_id ? `#${d.supplier_id}` : '')

function RowMenu({ doc, actions }: { doc: LegalDocument; actions: LegalDocumentActions }) {
  return (
    <div onClick={(e) => e.stopPropagation()}>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button type="button" variant="ghost" size="icon-sm" aria-label={`Thao tác giấy ${doc.doc_no || doc.doc_type_label}`}>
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
 * mờ đi. Bảng nạp đủ mọi giấy của hồ sơ rồi chia trang tại trình duyệt, mở sẵn ở trang có giấy được tô nổi. Khổ hẹp thành danh sách.
 * Mọi cột khai `hideable: false` và bảng không có `toolbar`: bảng con vài dòng không cần hàng *Tải lại / Cột* riêng
 * (hàng đó trước đây đứng lẻ giữa đầu mục *Giấy tờ* và bảng).
 */
export function LegalDocumentTable({ documents, actions, highlightId }: { documents: LegalDocument[]; actions: LegalDocumentActions; highlightId?: number | null }) {
  const today = todayInVietnam()
  const isMobile = useIsMobile()
  const showProcessors = canSeeProcessors(usePermission().can)
  const { pageRows, pagination } = useClientPagination(documents, 'giấy', { focusIndex: documents.findIndex((d) => d.id === highlightId) })
  const columns = useMemo<DataTableColumn<LegalDocument>[]>(
    () => [
      { key: 'doc_type', header: 'Loại giấy', width: 190, wrap: true, hideable: false, cell: (d) => <span className="font-medium">{d.doc_type_label}</span> },
      { key: 'doc_no', header: 'Số giấy', width: 150, wrap: true, hideable: false, cell: (d) => d.doc_no || <LegalBlank /> },
      { key: 'validity', header: 'Hiệu lực', width: 200, wrap: true, hideable: false, cell: (d) => <Validity doc={d} today={today} /> },
      { key: 'state', header: 'Tình trạng', width: 160, hideable: false, cell: (d) => (d.is_active ? <ExpiryStateBadge state={d.state} label={d.state_label} /> : <span className="text-xs text-muted-foreground">Ngưng</span>) },
      ...(showProcessors ? [{ key: 'supplier', header: 'Nơi gia công', width: 130, wrap: true, hideable: false, cell: (d: LegalDocument) => supplierOf(d) || <LegalBlank /> }] : []),
      { key: 'note', header: 'Ghi chú', width: 170, wrap: true, hideable: false, cell: (d) => noteOf(d) || <LegalBlank /> },
      { key: 'actions', header: 'Thao tác', width: 80, hideable: false, cell: (d) => <RowMenu doc={d} actions={actions} /> },
    ],
    [actions, today, showProcessors],
  )
  //  Điện thoại (duoc-CR-861): danh sách phẳng ngăn bằng vạch. Không dùng `mobileCard` của bảng vì nó tự vẽ khung, thành khung lồng khung trong thẻ hồ sơ.
  if (isMobile) {
    if (documents.length === 0) return <p className="py-2 text-xs text-muted-foreground">Hồ sơ chưa có giấy tờ nào.</p>
    return (
      <>
      <ul className="divide-y">
        {pageRows.map((d) => (
          <li key={d.id} className={cn('-mx-3 flex items-start justify-between gap-2 px-3 py-2.5 last:pb-1', !d.is_active && 'opacity-60', d.id === highlightId && 'bg-amber-200/70 dark:bg-amber-500/25')}>
            <div className="min-w-0 space-y-1">
              <div className="text-[13px] font-medium [overflow-wrap:anywhere]">{d.doc_type_label}{d.doc_no ? ` · ${d.doc_no}` : ''}</div>
              <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted-foreground">
                {d.is_active ? <ExpiryStateBadge state={d.state} label={d.state_label} /> : <span>Ngưng</span>}
                <Validity doc={d} today={today} />
              </div>
              {(supplierOf(d) || noteOf(d)) && <div className="text-xs text-muted-foreground [overflow-wrap:anywhere]">{[supplierOf(d), noteOf(d)].filter(Boolean).join(' · ')}</div>}
            </div>
            <div className="-mr-1.5 -mt-1.5 shrink-0"><RowMenu doc={d} actions={actions} /></div>
          </li>
        ))}
      </ul>
      <DataTablePagination {...pagination} />
      </>
    )
  }
  return (
    <DataTable
      columns={columns}
      rows={pageRows}
      pagination={pagination}
      getRowId={(d) => d.id}
      idColumn={false}
      emptyMessage="Hồ sơ chưa có giấy tờ nào."
      rowClassName={(d) => (d.id === highlightId ? 'bg-amber-200/70 dark:bg-amber-500/25' : d.is_active ? undefined : 'opacity-60')}
    />
  )
}
