const PREVIEW_COUNT = 3

/** Tên vài khoản đầu của một bộ, còn nữa thì thêm *+N*: *Bể vỡ, Rách nhãn, Thử máy +2*. */
export function summarizeItemNames(names: string[], count = PREVIEW_COUNT): string {
  if (names.length === 0) return 'Chưa có khoản nào'
  const rest = names.length - count
  return names.slice(0, count).join(', ') + (rest > 0 ? ` +${rest}` : '')
}
