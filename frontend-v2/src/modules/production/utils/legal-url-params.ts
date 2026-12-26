/** Số nguyên dương từ URL gõ tay (1,5 hay chữ thì về mặc định, khỏi ăn 422 của máy chủ). */
export function positiveIntOf(raw: string | null, fallback: number): number {
  const value = Number(raw)
  return Number.isSafeInteger(value) && value >= 1 ? value : fallback
}

/** Id trên URL; thiếu hoặc không hợp lệ thì coi như chưa lọc. */
export function positiveIdOf(raw: string | null): number | undefined {
  return positiveIntOf(raw, 0) || undefined
}
