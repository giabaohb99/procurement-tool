import type { AllowedProcessorRow, AllowedProcessorSortKey } from '../types/allowed-processor'

/** Dòng ma trận kèm cờ *đầu nhóm*: ô nhóm (nơi gia công hoặc tên pháp lý) chỉ hiện ở dòng đầu của mỗi đoạn liền nhau cùng nhóm. */
export type AllowedRow = AllowedProcessorRow & { showGroup: boolean }

export function markGroupStarts(rows: AllowedProcessorRow[], by: AllowedProcessorSortKey): AllowedRow[] {
  const groupOf = (r: AllowedProcessorRow) => (by === 'legal_name' ? r.legal_name_id : r.processor_id)
  const grouped = by !== 'record_no'
  return rows.map((r, i) => ({ ...r, showGroup: !grouped || i === 0 || groupOf(rows[i - 1]) !== groupOf(r) }))
}
