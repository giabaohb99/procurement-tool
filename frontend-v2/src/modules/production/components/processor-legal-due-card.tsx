import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { formatDate } from '@/shared/utils/format-date'
import { useLegalExpiring } from '../hooks/use-processor-docs'
import type { LegalExpiringItem } from '../types/processor'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'
import { legalRowTarget, withoutProcessorContractDocs } from '../utils/processor-documents'
import { DaysLeftCell, ToneBadge } from './expiry-cells'
import { LegalExpiringCard } from './legal-list-cards'

const COLUMNS: DataTableColumn<LegalExpiringItem>[] = [
  {
    key: 'legal_name', header: 'Tên pháp lý', width: 200, wrap: true, hideable: false,
    cell: (r) => (
      <div>
        <div className="font-medium">{r.legal_name}</div>
        <div className="text-xs text-muted-foreground">Hồ sơ số {r.record_no}</div>
      </div>
    ),
  },
  {
    key: 'doc_type_label', header: 'Giấy', width: 195, wrap: true,
    cell: (r) => (
      <div>
        <div>{r.doc_type_label}</div>
        {r.doc_no && <div className="text-xs text-muted-foreground">{r.doc_no}</div>}
      </div>
    ),
  },
  { key: 'valid_to', header: 'Ngày hết hạn', width: 110, cell: (r) => formatDate(r.valid_to ?? '') },
  { key: 'days_left', header: 'Còn lại', width: 135, cell: (r) => <DaysLeftCell days={r.days_left} state={r.state} /> },
  {
    key: 'state', header: 'Tình trạng', width: 168,
    cell: (r) => <ToneBadge badge={{ label: r.state_label, tone: PROCESSOR_STATE_TONE[r.state] ?? 'neutral' }} />,
  },
  { key: 'affected_products', header: 'Mã bị ảnh hưởng', width: 130, align: 'right', cell: (r) => r.affected_products || '' },
]

/** Số dòng bày sẵn; phần còn lại nằm sau nút *Xem tất cả*, khỏi bắt cuộn dài qua cả trăm giấy. */
const PREVIEW_ROWS = { mobile: 5, desktop: 10 }

/**
 * Nhóm *Giấy pháp lý sản phẩm* dưới bảng chính của màn Hạn giấy tờ nơi gia công, chỉ dựng khi người xem có `legal_name.read`.
 * `withinDays` bỏ trống = chưa biết mốc nhắc của bảng chính nên chưa gọi máy chủ (N1). Bấm một dòng mở đúng giấy trong hồ sơ.
 */
export function ProcessorLegalDueCard({ withinDays }: { withinDays?: number }) {
  const navigate = useNavigate()
  const isMobile = useIsMobile()
  const [expanded, setExpanded] = useState(false)
  const legal = useLegalExpiring({ within_days: withinDays, size: 200 }, withinDays !== undefined)
  const rows = useMemo(() => withoutProcessorContractDocs(legal.data?.items ?? []), [legal.data])
  const preview = isMobile ? PREVIEW_ROWS.mobile : PREVIEW_ROWS.desktop
  const heading = (
    <div className="min-w-0 flex-1">
      <h2 className="text-sm font-semibold">Giấy pháp lý sản phẩm</h2>
      <p className="text-xs text-muted-foreground">Giấy trong hồ sơ pháp lý đã hết hạn, sắp hết hạn hoặc đang gia hạn.</p>
    </div>
  )
  return (
    <Card className="p-4 max-md:p-3">
      <DataTable
        //  Bảng này không có ô lọc: khỏi hiện nút Xóa lọc theo tham số URL của bảng chính.
        filtersActive={false}
        toolbar={heading}
        mobileToolbar={heading}
        columns={COLUMNS}
        rows={expanded ? rows : rows.slice(0, preview)}
        getRowId={(r) => r.id}
        idColumn={false}
        isLoading={legal.isLoading}
        isError={legal.isError}
        onRefresh={() => void legal.refetch()}
        onRowClick={(r) => void navigate(legalRowTarget(r))}
        mobileCard={(r) => <LegalExpiringCard row={r} />}
        storageKey="production.processor-documents.legal"
        emptyMessage="Không có giấy pháp lý sản phẩm nào cần chú ý."
      />
      {rows.length > preview && (
        <Button type="button" variant="ghost" size="sm" className="mt-2 w-full text-primary" aria-expanded={expanded} onClick={() => setExpanded((v) => !v)}>
          {expanded ? 'Thu gọn' : `Xem tất cả ${rows.length} giấy`}
        </Button>
      )}
    </Card>
  )
}
