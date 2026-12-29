import type { StatusTone } from '@/shared/ui/status-tone'

/** Tình trạng một nhánh duyệt của đơn (lưới bảy bộ phận và dãy bộ phận trong khung ghi). */
const STATE: Record<number, { label: string; tone: StatusTone; dot: string }> = {
  1: { label: 'Chưa tới lượt', tone: 'neutral', dot: 'bg-muted-foreground/40' },
  2: { label: 'Chờ duyệt', tone: 'pending', dot: 'bg-amber-500' },
  3: { label: 'Đã duyệt', tone: 'done', dot: 'bg-emerald-600' },
  4: { label: 'Trả lại', tone: 'returned', dot: 'bg-red-600' },
  5: { label: 'Từ chối', tone: 'danger', dot: 'bg-red-600' },
  6: { label: 'Giữ kết quả', tone: 'done', dot: 'bg-emerald-600' },
  7: { label: 'Kẹt, không ra người duyệt', tone: 'danger', dot: 'bg-red-600' },
  8: { label: 'Đã dừng', tone: 'neutral', dot: 'bg-muted-foreground/40' },
}

export function branchState(state: number) {
  return STATE[state] ?? STATE[1]
}

/** Đã ký ở lượt này, hoặc giữ kết quả lần gửi trước. */
export function isSigned(state: number): boolean {
  return state === 3 || state === 6
}
