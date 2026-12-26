import type { StatusTone } from '@/shared/ui/status-tone'
import type { ReceiveState } from '../types/production-progress'

/** Tình trạng nhận của một dòng đơn: so số đã nhận về với số đặt. */
export const RECEIVE_STATE_DEFS: Record<ReceiveState, { label: string; tone: StatusTone }> = {
  none: { label: 'Chưa nhận', tone: 'neutral' },
  partial: { label: 'Nhận một phần', tone: 'partial' },
  full: { label: 'Nhận đủ', tone: 'done' },
}
