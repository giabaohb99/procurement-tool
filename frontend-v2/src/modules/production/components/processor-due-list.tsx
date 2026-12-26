import { useState } from 'react'
import { useLocation } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { useCrudSourceOptions } from '@/shared/crud'
import type { DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { DUE_FILTER_ALL as ALL, DUE_PARAM as P, useDueListUrl, useSharedDueFilters } from '../hooks/use-due-list-url'
import { useProcessorDue } from '../hooks/use-processor-docs'
import { buildSelectFilter, useSharedDueFilterBoxes } from '../hooks/use-shared-due-filter-boxes'
import type { DueItem } from '../types/processor'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'
import { describeDueDocument, kindOptions } from '../utils/processor-documents'
import { DueContractSheet } from './due-contract-sheet'
import { DueLicenseSheet } from './due-license-sheet'
import { DueListTable } from './due-list-table'
import { DaysLeftCell, ToneBadge } from './expiry-cells'
import { ProcessorDueCard } from './processor-due-card'
import { ProcessorImportButton } from './processor-import-button'

/** Loại giấy và công ty ký nằm ở dòng phụ dưới số giấy (duoc-CR-871), để Còn lại và Tình trạng thấy ngay ở laptop không phải kéo ngang. */
const COLUMNS: DataTableColumn<DueItem>[] = [
  {
    key: 'supplier_name', header: 'Nơi gia công', width: 178, wrap: true, hideable: false,
    cell: (r) => (
      <div>
        <div className="font-medium">{r.supplier_name || r.supplier_code}</div>
        {r.supplier_code && <div className="text-xs text-muted-foreground">{r.supplier_code}</div>}
      </div>
    ),
  },
  {
    key: 'doc_label', header: 'Giấy / hợp đồng', width: 215, wrap: true,
    cell: (r) => {
      const detail = describeDueDocument(r)
      return (
        <div>
          <div>{r.doc_label}</div>
          {detail && <div className="text-xs text-muted-foreground">{detail}</div>}
        </div>
      )
    },
  },
  { key: 'end_date', header: 'Ngày hết hạn', width: 110, cell: (r) => formatDate(r.end_date ?? '') },
  { key: 'days_left', header: 'Còn lại', width: 135, cell: (r) => <DaysLeftCell days={r.days_left} state={r.state} /> },
  {
    key: 'state', header: 'Tình trạng', width: 168,
    cell: (r) => <ToneBadge badge={{ label: r.state_label, tone: PROCESSOR_STATE_TONE[r.state] ?? 'neutral' }} />,
  },
  { key: 'renewal_note', header: 'Ghi chú gia hạn', width: 130, wrap: true, cell: (r) => r.renewal_note },
]

/** Danh sách *Giấy của nơi gia công*: hợp đồng gia công và giấy phép trong một bảng. Bấm dòng nào cũng mở khung tại chỗ. */
export function ProcessorDueList({ warnDays }: { warnDays: number }) {
  const { can } = usePermission()
  const location = useLocation()
  const [opened, setOpened] = useState<DueItem | null>(null)
  const url = useDueListUrl()
  const { supplierId, within } = useSharedDueFilters()
  const shared = useSharedDueFilterBoxes(url)
  const kinds = kindOptions(can('contract', 'read'), can('supplier_license', 'read'))
  //  Rà cụm 2 vòng 2, V1: ô bị ẩn theo quyền (hoặc lựa chọn không có trong ô) thì KHÔNG lấy giá trị trên URL gửi lên, kẻo
  //  đường dẫn ai đó gửi kèm `company=` / `kind=license` âm thầm thu hẹp bảng mà người xem không thấy ô nào để bỏ.
  const kindRaw = url.getParam(P.kind)
  const kind = kinds.some((o) => o.value === kindRaw) ? kindRaw : ALL
  const canCompany = can('company', 'read')
  const company = canCompany ? url.getParam(P.company) : ALL
  const { data: companies } = useCrudSourceOptions(canCompany ? { url: '/api/companies' } : undefined)
  const companyOptions = [{ value: ALL, label: 'Tất cả công ty ký' }, ...(companies ?? []).map((c) => ({ value: String(c.value), label: c.label }))]

  const query = useProcessorDue({
    q: url.q || undefined,
    state: url.state === ALL ? undefined : url.state,
    kind: kind === ALL ? undefined : kind,
    supplier_id: supplierId,
    company_id: company === ALL ? undefined : Number(company),
    within_days: within,
    page: url.page,
    size: url.pageSize,
  })
  return (
    <>
      <DueListTable
        url={url}
        query={query}
        warnDays={warnDays}
        withValidState
        extraFilters={[
          buildSelectFilter(url, P.kind, 'Loại', kind, kinds),
          ...shared.supplier,
          ...(canCompany && can('contract', 'read') ? [buildSelectFilter(url, P.company, 'Công ty ký', company, companyOptions)] : []),
          shared.within,
        ]}
        columns={COLUMNS}
        getRowId={(r) => `${r.kind}-${r.id}`}
        onRowClick={setOpened}
        mobileCard={(r) => <ProcessorDueCard row={r} />}
        mobileExtraButton={<ProcessorImportButton kind="license" compact />}
        searchPlaceholder="Tìm mã hợp đồng, số giấy, tên nơi gia công…"
        searchPlaceholderShort="Tìm số giấy, nơi gia công…"
        storageKey="production.processor-documents"
        emptyMessage="Không có giấy tờ nào cần chú ý."
        emptyFilteredMessage="Không có giấy tờ nào khớp bộ lọc này."
      />
      {opened?.kind === 'license' && <DueLicenseSheet row={opened} onClose={() => setOpened(null)} />}
      {opened?.kind === 'contract' && (
        <DueContractSheet row={opened} backTo={location.pathname + location.search} onClose={() => setOpened(null)} />
      )}
    </>
  )
}
