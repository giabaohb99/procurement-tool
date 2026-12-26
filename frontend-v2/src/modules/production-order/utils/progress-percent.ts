/**
 * Phần trăm tiến độ của một chứng từ nhiều dòng (A1 chốt 26/12): TRUNG BÌNH phần trăm từng dòng, mỗi dòng chặn
 * trên ở 100. Không cộng số lượng các dòng vì mỗi dòng một đơn vị (gói, chai, hộp). Dòng có tổng 0 bị bỏ qua;
 * không còn dòng nào thì trả `null` (màn để trống, không ghi 0%).
 *
 * Ví dụ: dòng A nhận 3.000 / 5.000 (60%), dòng B nhận 800 / 720 (chặn 100%): (60 + 100) / 2 = 80.
 */
export function averageLinePercent(lines: { done: number; total: number }[]): number | null {
  const valid = lines.filter((line) => line.total > 0)
  if (!valid.length) return null
  const sum = valid.reduce((acc, line) => acc + Math.min(100, Math.max(0, (line.done / line.total) * 100)), 0)
  return Math.round(sum / valid.length)
}
