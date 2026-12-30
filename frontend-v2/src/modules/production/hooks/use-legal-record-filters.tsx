import type { ReactNode } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import {
  LEGAL_BIZ_STATUS, LEGAL_CATEGORY, LEGAL_EXPIRY_STATE, LEGAL_OWNERSHIP, LEGAL_PARTY_ROLE, LEGAL_SUPPLY_MODE,
} from '@/shared/constants/statuses'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { LegalRefFilter } from '../components/legal-ref-filter'
import type { LegalRecordListParams } from '../types/legal'
import { canSeeProcessors } from '../utils/processor-visibility'
import { LEGAL_RECORD_URL_KEYS as K } from './use-legal-record-list-params'
import { useLegalRefNames, type LegalFilterKind } from './use-legal-ref-names'

const ALL = 'all'

/** Một ô lọc: `text` là giá trị đang chọn bằng chữ (trống khi chưa lọc), `primary` là ô luôn bày ở màn rộng. */
export type LegalRecordFilter = { key: string; label: string; text: string; primary: boolean; kind?: LegalFilterKind; control: ReactNode }

const CODE_FILTERS = [
  { key: K.state, param: 'state', label: 'Tình trạng hạn', any: 'Mọi tình trạng hạn', options: LEGAL_EXPIRY_STATE, primary: true },
  { key: K.category, param: 'category', label: 'Loại', any: 'Mọi loại', options: LEGAL_CATEGORY, primary: true },
  { key: K.biz, param: 'biz_status', label: 'Hiện trạng', any: 'Mọi hiện trạng', options: LEGAL_BIZ_STATUS, primary: true },
  { key: K.ownership, param: 'ownership_type', label: 'Hình thức sở hữu', any: 'Mọi hình thức sở hữu', options: LEGAL_OWNERSHIP, primary: false },
  { key: K.supply, param: 'supply_mode', label: 'Nguồn hàng', any: 'Mọi nguồn hàng', options: LEGAL_SUPPLY_MODE, primary: false },
  { key: K.partyRole, param: 'party_role', label: 'Vai của bên', any: 'Mọi vai của bên', options: LEGAL_PARTY_ROLE, primary: false },
] as const

const REF_FILTERS = [
  { key: K.brand, param: 'brand_id', kind: 'brand', label: 'Thương hiệu', any: 'Mọi thương hiệu' },
  { key: K.company, param: 'company_id', kind: 'company', label: 'Công ty trong phạm vi', any: 'Mọi công ty trong phạm vi' },
  { key: K.processor, param: 'processor_id', kind: 'supplier', label: 'Nơi gia công', any: 'Mọi nơi gia công' },
  { key: K.invoice, param: 'invoice_company_id', kind: 'company', label: 'Công ty nhận hóa đơn', any: 'Mọi công ty nhận hóa đơn' },
] as const

/** Các ô lọc của tab *Theo hồ sơ* (B10), dùng chung cho thanh màn rộng, tờ *Bộ lọc* và dải chip ở điện thoại. */
export function useLegalRecordFilters(params: LegalRecordListParams, setFilter: (next: Record<string, string | null>) => void) {
  const party = useUrlSearchParam(K.party)
  const nameOf = useLegalRefNames()
  const showProcessors = canSeeProcessors(usePermission().can)

  const codeFilters: LegalRecordFilter[] = CODE_FILTERS.map((f) => {
    const value = params[f.param]
    return {
      key: f.key, label: f.label, primary: f.primary,
      text: f.options.find((o) => o.value === String(value))?.label ?? '',
      control: (
        <Select value={value === undefined ? ALL : String(value)} onValueChange={(v) => setFilter({ [f.key]: v === ALL ? null : v })}>
          <SelectTrigger className="h-9 w-full" aria-label={f.label}><SelectValue /></SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>{f.any}</SelectItem>
            {f.options.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
          </SelectContent>
        </Select>
      ),
    }
  })
  const partyFilter: LegalRecordFilter = {
    key: K.party, label: 'Tên bên', primary: false, text: params.party ?? '',
    control: (
      <SearchField value={party.value} onChange={(v) => { party.setValue(v); setFilter({}) }} placeholder="Tên bên của hồ sơ…" aria-label="Tên bên" className="h-9 w-full" />
    ),
  }
  const refFilters: LegalRecordFilter[] = REF_FILTERS.filter((f) => f.kind !== 'supplier' || showProcessors).map((f) => {
    const value = params[f.param]
    return {
      key: f.key, label: f.label, primary: false, kind: f.kind,
      text: value === undefined ? '' : nameOf(f.kind, value),
      control: (
        <LegalRefFilter kind={f.kind} value={value} label={f.label} placeholder={f.any} onChange={(id) => setFilter({ [f.key]: id === undefined ? null : String(id) })} />
      ),
    }
  })
  return { filters: [...codeFilters, partyFilter, ...refFilters], clearParty: () => party.setValue('') }
}
