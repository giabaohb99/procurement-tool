/**
 * Phần trăm tiến độ của một chứng từ nhiều dòng (A1 chốt 26/12): TRUNG BÌNH phần trăm từng dòng, mỗi dòng chặn
 * trên ở 100. Không cộng số lượng các dòng vì mỗi dòng một đơn vị (gói, chai, hộp). Dòng có tổng 0 bị bỏ qua;
 * không còn dòng nào thì trả `null` (màn để trống, không ghi 0%).
 *
 * Ví dụ: dòng A nhận 3.000 / 5.000 (60%), dòng B nhận 800 / 720 (chặn 100%): (60 + 100) / 2 = 80.
 *
 * Plan điều 28 (bổ sung 26/12): mẫu số là số CÒN HIỆU LỰC = số cần trừ phần đã *Bỏ phần còn lại* (`skipped`).
 * Dòng bỏ hết không còn gì để làm nên không tính vào trung bình. Ví dụ dòng cần 1.000, bỏ 400, đã nhận 300: 50%.
 */
export function averageLinePercent(lines: { done: number; total: number; skipped?: number }[]): number | null {
  const valid = lines
    .map((line) => ({ done: line.done, total: line.total - (line.skipped ?? 0) }))
    .filter((line) => line.total > 0)
  if (!valid.length) return null
  const sum = valid.reduce((acc, line) => acc + Math.min(100, Math.max(0, (line.done / line.total) * 100)), 0)
  return Math.round(sum / valid.length)
}

/** Phần trăm của một số trên một số, làm tròn; không có tổng thì 0. Vượt 100 vẫn ghi số thật. */
export function percentOf(value: string | number, total: string | number): number {
  const target = Number(total)
  return target > 0 ? Math.max(0, Math.round((Number(value) / target) * 100)) : 0
}
