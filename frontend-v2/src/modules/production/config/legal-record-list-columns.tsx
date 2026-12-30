import type { DataTableColumn } from '@/shared/data-table'
import { formatDate } from '@/shared/utils/format-date'
import { ExpiryStateBadge, LegalActiveBadge, LegalBizStatusBadge, LegalBlank } from '../components/legal-state-badge'
import type { LegalRecordListItem } from '../types/legal'
import { describeScopes, partyNameOf } from '../utils/legal-record-summary'

/** Cột của tab *Theo hồ sơ* (B10). Cột phụ ẩn sẵn, bật lại ở nút *Cột*. */
export const LEGAL_RECORD_COLUMNS: DataTableColumn<LegalRecordListItem>[] = [
  {
    key: 'legal_name', header: 'Tên pháp lý', width: 200, wrap: true, sortable: true, hideable: false,
    cell: (r) => (
      <div>
        <div className="font-medium">{r.legal_name}</div>
        <div className="flex flex-wrap items-center gap-1.5 text-xs text-muted-foreground">
          <span className="font-mono text-[11px]">{r.legal_name_code}</span>
          {!r.is_active && <LegalActiveBadge active={false} />}
        </div>
      </div>
    ),
  },
  {
    key: 'parties', header: 'Các bên', width: 150, wrap: true,
    cell: (r) =>
      r.parties.length === 0 ? <LegalBlank /> : (
        <ul className="space-y-1">
          {r.parties.map((p) => (
            <li key={p.id}>
              <div>{partyNameOf(p)}</div>
              <div className="text-xs text-muted-foreground">{p.party_role_label}</div>
            </li>
          ))}
        </ul>
      ),
  },
  { key: 'category', header: 'Loại', width: 115, wrap: true, sortable: true, cell: (r) => r.category_label || <LegalBlank /> },
  { key: 'biz_status', header: 'Hiện trạng', width: 150, sortable: true, cell: (r) => <LegalBizStatusBadge status={r.biz_status} label={r.biz_status_label} /> },
  {
    //  Ngày hết hạn gần nhất đi kèm dưới nhãn để bảng vừa màn 13 inch; cột ngày riêng (xếp được) ẩn sẵn.
    key: 'state', header: 'Tình trạng hạn', width: 170, wrap: true, sortable: true,
    cell: (r) => (
      <div className="space-y-0.5">
        <ExpiryStateBadge state={r.state} label={r.state_label} />
        {r.nearest_valid_to && <div className="text-xs text-muted-foreground tabular-nums">Đến {formatDate(r.nearest_valid_to)}</div>}
      </div>
    ),
  },
  {
    key: 'nearest_valid_to', header: 'Hết hạn gần nhất', width: 140, sortable: true, defaultHidden: true,
    cell: (r) => (r.nearest_valid_to ? <span className="tabular-nums">{formatDate(r.nearest_valid_to)}</span> : <LegalBlank />),
  },
  {
    key: 'scopes', header: 'Phạm vi', width: 150, wrap: true,
    cell: (r) => <div className="space-y-0.5">{describeScopes(r.scopes, r.processors_hidden).map((line) => <div key={line}>{line}</div>)}</div>,
  },
  {
    key: 'product_count', header: 'Mã đang dùng', width: 120, defaultHidden: true, align: 'right', headerAlign: 'right',
    cell: (r) => (r.product_count > 0 ? <span className="tabular-nums">{r.product_count}</span> : <LegalBlank />),
  },
  { key: 'active_ingredient', header: 'Hoạt chất', width: 200, wrap: true, defaultHidden: true, cell: (r) => r.active_ingredient || <LegalBlank /> },
  { key: 'ownership_type', header: 'Hình thức sở hữu', width: 170, wrap: true, defaultHidden: true, cell: (r) => (r.ownership_type ? r.ownership_type_label : <LegalBlank />) },
  { key: 'supply_mode', header: 'Nguồn hàng', width: 150, defaultHidden: true, cell: (r) => (r.supply_mode ? r.supply_mode_label : <LegalBlank />) },
  { key: 'invoice_company', header: 'Công ty nhận hóa đơn', width: 190, wrap: true, defaultHidden: true, cell: (r) => r.invoice_company_name || <LegalBlank /> },
]
