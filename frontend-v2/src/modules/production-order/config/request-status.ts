import type { StatusTone } from '@/shared/ui/status-tone'

/** Bảy trạng thái của Yêu cầu sản xuất (hợp đồng API mục 5.1, một cột `status`). */
export const REQUEST_STATUS = {
  DRAFT: 10,
  PENDING: 20,
  WAITING_ORDER: 30,
  IN_PROGRESS: 40,
  COMPLETED: 50,
  RETURNED: 60,
  CANCELLED: 70,
} as const

export const REQUEST_STATUS_DEFS: { code: number; label: string; tone: StatusTone }[] = [
  { code: 10, label: 'Nháp', tone: 'neutral' },
  { code: 20, label: 'Chờ duyệt', tone: 'pending' },
  { code: 30, label: 'Đã duyệt, chờ lên đơn', tone: 'progress' },
  { code: 40, label: 'Đang thực hiện', tone: 'progress' },
  { code: 50, label: 'Hoàn thành', tone: 'done' },
  { code: 60, label: 'Bị trả lại', tone: 'returned' },
  { code: 70, label: 'Đã hủy', tone: 'danger' },
]

export function requestStatusDef(code: number) {
  return REQUEST_STATUS_DEFS.find((def) => def.code === code) ?? { code, label: `Trạng thái ${code}`, tone: 'neutral' as StatusTone }
}
