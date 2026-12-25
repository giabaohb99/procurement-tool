import { LEGAL_PARTY_ROLE_CODE } from '@/shared/constants/statuses'
import type { LegalParty, LegalPartyItem } from '../types/legal'
import { nextRowUid } from './legal-scope-row'

export const MAX_PARTY_ROWS = 50
export const MAX_PARTY_TEXT = 255

/** Dòng bên đang sửa. `label` là tên công ty / nhà cung cấp đã chọn (BE-9), để hiện kể cả khi không nằm trong danh sách chọn. */
export type PartyRow = {
  uid: string
  id?: number
  party_role: number
  party_name: string
  company_id: number | null
  supplier_id: number | null
  note: string
  label: string
}

export function rowsFromParties(parties: LegalParty[]): PartyRow[] {
  return parties.map((p) => ({
    uid: nextRowUid(),
    id: p.id,
    party_role: p.party_role,
    party_name: p.party_name ?? '',
    company_id: p.company_id,
    supplier_id: p.supplier_id,
    note: p.note ?? '',
    label: p.company_id ? p.company_name || `#${p.company_id}` : p.supplier_id ? p.supplier_name || `#${p.supplier_id}` : '',
  }))
}

export function emptyPartyRow(): PartyRow {
  return { uid: nextRowUid(), party_role: LEGAL_PARTY_ROLE_CODE.OTHER, party_name: '', company_id: null, supplier_id: null, note: '', label: '' }
}

/** Giá trị của ô *Công ty, đơn vị*: `company:<id>`, `supplier:<id>`, `text:<tên gõ tay>`, rỗng khi chưa ghi. */
export function readPartyValue(row: PartyRow): string {
  if (row.company_id !== null) return `company:${row.company_id}`
  if (row.supplier_id !== null) return `supplier:${row.supplier_id}`
  const name = row.party_name.trim()
  return name ? `text:${name}` : ''
}

/** Phần đổi của dòng khi chọn ở ô *Công ty, đơn vị*: luôn chỉ còn MỘT cách ghi (công ty, nơi gia công, hoặc tên gõ tay). */
export function writePartyValue(value: string, label: string): Partial<PartyRow> {
  const empty = { party_name: '', company_id: null, supplier_id: null, label: '' }
  const cut = value.indexOf(':')
  const kind = value.slice(0, cut)
  const rest = value.slice(cut + 1)
  if (kind === 'company') return { ...empty, company_id: Number(rest), party_name: label.slice(0, MAX_PARTY_TEXT), label }
  if (kind === 'supplier') return { ...empty, supplier_id: Number(rest), party_name: label.slice(0, MAX_PARTY_TEXT), label }
  if (kind === 'text') return { ...empty, party_name: rest }
  return empty
}

/**
 * Chuẩn bị `PUT .../parties`: dòng trống hẳn bị bỏ; dòng chỉ có ghi chú (không tên, không công ty, không nhà cung cấp), chữ dài quá trần đều bị từ chối với câu nêu số dòng. Giữ `id` của dòng cũ (vắng mặt là xóa).
 */
export function buildPartyItems(rows: PartyRow[]): { items: LegalPartyItem[]; error: string | null } {
  const items: LegalPartyItem[] = []
  for (let i = 0; i < rows.length; i++) {
    const row = rows[i]
    const n = i + 1
    const name = row.party_name.trim()
    const note = row.note.trim()
    if (!name && !note && row.company_id === null && row.supplier_id === null) continue
    if (!name && row.company_id === null && row.supplier_id === null) return { items: [], error: `Dòng ${n}: chưa chọn công ty, đơn vị` }
    if (name.length > MAX_PARTY_TEXT || note.length > MAX_PARTY_TEXT) return { items: [], error: `Dòng ${n}: tên và ghi chú tối đa ${MAX_PARTY_TEXT} ký tự` }
    items.push({
      ...(row.id === undefined ? {} : { id: row.id }),
      party_role: row.party_role,
      party_name: name,
      company_id: row.company_id,
      supplier_id: row.supplier_id,
      note,
    })
  }
  if (items.length > MAX_PARTY_ROWS) return { items: [], error: `Tối đa ${MAX_PARTY_ROWS} bên` }
  return { items, error: null }
}
