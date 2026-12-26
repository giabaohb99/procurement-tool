import { useState } from 'react'
import { useLocation } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { LEGAL_DOC_TYPE } from '@/shared/constants/statuses'
import type { DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { DUE_FILTER_ALL as ALL, DUE_PARAM as P, useDueListUrl, useSharedDueFilters } from '../hooks/use-due-list-url'
import { useLegalRefNames } from '../hooks/use-legal-ref-names'
import { useLegalExpiring } from '../hooks/use-processor-docs'
import { buildSelectFilter, useSharedDueFilterBoxes } from '../hooks/use-shared-due-filter-boxes'
import type { LegalExpiringItem } from '../types/processor'
import { PROCESSOR_STATE_TONE } from '../utils/expiry-display'
import { positiveIdOf } from '../utils/legal-url-params'
import { buildLegalDueParams, LEGAL_DOC_TYPE_PROCESSOR_CONTRACT, LEGAL_DUE_STATES } from '../utils/processor-documents'
import { DueLegalDocumentSheet } from './due-legal-document-sheet'
import { DueListTable } from './due-list-table'
import { DaysLeftCell, ToneBadge } from './expiry-cells'
import { LegalExpiringCard } from './legal-list-cards'
import { LegalRefFilter } from './legal-ref-filter'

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

const DOC_TYPE_OPTIONS = [
  { value: ALL, label: 'Tất cả loại giấy' },
  ...LEGAL_DOC_TYPE.filter((o) => o.value !== String(LEGAL_DOC_TYPE_PROCESSOR_CONTRACT)).map((o) => ({ value: o.value, label: o.label })),
]

/**
 * Danh sách *Giấy pháp lý sản phẩm*, chỉ dựng khi người xem có `legal_name.read`. Bỏ giấy *Hợp đồng với nơi gia công* vì hạn hợp đồng
 * đã ở danh sách kia (quyết 18). `withinDays` bỏ trống = chưa biết mốc nhắc chung nên chưa gọi máy chủ (N1).
 */
export function LegalDueList({ withinDays, warnDays }: { withinDays?: number; warnDays: number }) {
  const { can } = usePermission()
  const location = useLocation()
  const [opened, setOpened] = useState<LegalExpiringItem | null>(null)
  const url = useDueListUrl()
  const { supplierId } = useSharedDueFilters()
  const shared = useSharedDueFilterBoxes(url)
  const nameOf = useLegalRefNames()
  //  Đường dẫn do người gõ tay: giá trị lạ hoặc ô bị ẩn theo quyền thì bỏ, khỏi ăn 422 hay lọc ngầm.
  const state = LEGAL_DUE_STATES.find((s) => s === url.state)
  const docTypeRaw = url.getParam(P.docType)
  const docType = DOC_TYPE_OPTIONS.some((o) => o.value === docTypeRaw) ? docTypeRaw : ALL
  const canBrand = can('product', 'read')
  const brandId = canBrand ? positiveIdOf(url.getParam(P.brand)) : undefined

  const query = useLegalExpiring(
    {
      ...buildLegalDueParams(withinDays, supplierId, state),
      doc_type: docType === ALL ? undefined : Number(docType),
      brand_id: brandId,
      //  Máy chủ bỏ qua từ khóa dưới 2 ký tự; không gửi để khỏi tưởng là đang lọc.
      q: url.q.length >= 2 ? url.q : undefined,
      page: url.page,
      size: url.pageSize,
    },
    withinDays !== undefined,
  )
  const brandFilter = {
    key: P.brand, label: 'Thương hiệu', value: brandId ? String(brandId) : '', text: brandId ? nameOf('brand', brandId) : '',
    node: <LegalRefFilter kind="brand" value={brandId} onChange={(id) => url.setFilter(P.brand)(id === undefined ? ALL : String(id))} className="w-full" />,
  }
  return (
    <>
      <DueListTable
        url={{ ...url, state: state ?? ALL }}
        query={query}
        warnDays={warnDays}
        extraFilters={[
          buildSelectFilter(url, P.docType, 'Loại giấy', docType, DOC_TYPE_OPTIONS),
          ...shared.supplier,
          ...(canBrand ? [brandFilter] : []),
          shared.within,
        ]}
        columns={COLUMNS}
        getRowId={(r) => r.id}
        onRowClick={setOpened}
        mobileCard={(r) => <LegalExpiringCard row={r} />}
        searchPlaceholder="Tìm tên pháp lý, hoạt chất, số giấy…"
        searchPlaceholderShort="Tìm tên, số giấy…"
        storageKey="production.processor-documents.legal"
        emptyMessage="Không có giấy pháp lý sản phẩm nào cần chú ý."
        emptyFilteredMessage="Không có giấy pháp lý sản phẩm nào khớp bộ lọc này."
      />
      {opened && <DueLegalDocumentSheet row={opened} backTo={location.pathname + location.search} onClose={() => setOpened(null)} />}
    </>
  )
}
