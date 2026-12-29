/** Ngày dự kiến có hàng so với ngày yêu cầu sẵn kho (plan điều 62). `days` dương là muộn, âm là sớm. */
export interface DueNote {
  days: number
  late: boolean
  text: string
}

const DAY_MS = 86_400_000

/** Hai ngày dạng `yyyy-mm-dd`; thiếu một trong hai thì chưa so được. */
export function dueNote(plan: string | null | undefined, target: string | null | undefined): DueNote | null {
  if (!plan || !target) return null
  const days = Math.round((Date.parse(plan.slice(0, 10)) - Date.parse(target.slice(0, 10))) / DAY_MS)
  if (Number.isNaN(days)) return null
  if (days === 0) return { days, late: false, text: 'Đúng hẹn' }
  return { days, late: days > 0, text: days > 0 ? `Muộn ${days} ngày` : `Sớm ${-days} ngày` }
}

/** Ngày yêu cầu sẵn kho của đơn: sớm nhất trong các dòng, vì dòng đó cần hàng trước. */
export function earliestNeed(lines: { need_date?: string | null }[]): string | null {
  return lines.map((line) => line.need_date ?? '').filter(Boolean).sort()[0] ?? null
}
