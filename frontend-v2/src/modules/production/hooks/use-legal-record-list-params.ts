import { useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import {
  LEGAL_BIZ_STATUS, LEGAL_CATEGORY, LEGAL_EXPIRY_STATE, LEGAL_OWNERSHIP, LEGAL_PARTY_ROLE, LEGAL_SUPPLY_MODE,
} from '@/shared/constants/statuses'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { LegalRecordListParams } from '../types/legal'
import { positiveIdOf } from '../utils/legal-url-params'
import { canSeeProcessors } from '../utils/processor-visibility'

/** Tham số URL của tab *Theo hồ sơ*: tiền tố `r` để không đè bộ lọc của hai tab bên cạnh. */
export const LEGAL_RECORD_URL_KEYS = {
  q: 'rq', category: 'rcat', biz: 'rbiz', ownership: 'rown', supply: 'rsupply', state: 'rstate', party: 'rparty', partyRole: 'rrole',
  brand: 'rbrand', company: 'rcompany', processor: 'rproc', invoice: 'rinvoice', page: 'rpage', size: 'rsize',
} as const
export const LEGAL_RECORD_SORT_PREFIX = 'r.'
const SORT_KEYS = ['legal_name', 'category', 'biz_status', 'state', 'nearest_valid_to']

/** Bộ lọc và thứ tự đang xem của tab *Theo hồ sơ*; bảng và nút *Xuất Excel* đọc chung. Giá trị lạ trên URL bị bỏ, khỏi ăn 422. */
export function useLegalRecordListParams(): LegalRecordListParams {
  const [searchParams] = useSearchParams()
  const showProcessors = canSeeProcessors(usePermission().can)
  const { sortBy, sortDir } = useUrlSort(LEGAL_RECORD_SORT_PREFIX)
  const K = LEGAL_RECORD_URL_KEYS
  const codeOf = (key: string, options: readonly { value: string }[]) => {
    const raw = searchParams.get(key)
    return options.some((o) => o.value === raw) ? Number(raw) : undefined
  }
  //  Máy chủ bỏ qua từ khóa dưới 2 ký tự; không gửi để khỏi tưởng là đang lọc.
  const textOf = (key: string) => {
    const text = (searchParams.get(key) ?? '').trim().slice(0, 100)
    return text.length >= 2 ? text : undefined
  }
  const idOf = (key: string) => positiveIdOf(searchParams.get(key))
  const sorting = SORT_KEYS.includes(sortBy)
  return {
    q: textOf(K.q),
    category: codeOf(K.category, LEGAL_CATEGORY),
    biz_status: codeOf(K.biz, LEGAL_BIZ_STATUS),
    ownership_type: codeOf(K.ownership, LEGAL_OWNERSHIP),
    supply_mode: codeOf(K.supply, LEGAL_SUPPLY_MODE),
    state: codeOf(K.state, LEGAL_EXPIRY_STATE),
    party: textOf(K.party),
    party_role: codeOf(K.partyRole, LEGAL_PARTY_ROLE),
    brand_id: idOf(K.brand),
    company_id: idOf(K.company),
    //  Thiếu quyền thì bỏ, gửi lên là máy chủ trả 403.
    processor_id: showProcessors ? idOf(K.processor) : undefined,
    invoice_company_id: idOf(K.invoice),
    sort_by: sorting ? sortBy : undefined,
    sort_dir: sorting ? (sortDir === 'desc' ? 'desc' : 'asc') : undefined,
  }
}
