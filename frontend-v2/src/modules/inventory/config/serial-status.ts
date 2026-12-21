import { TONE_CLASS } from '@/shared/ui/status-tone'

/**
 * Trạng thái trong sổ seri (`StockSerialStatus`, hợp đồng seri mục 6). Máy chủ trả sẵn `status_label`; bảng này chỉ cho ô lọc
 * và màu nhãn. Khi `gen_status_ts` sinh hằng dùng chung thì đổi sang hằng đó.
 */
export const SERIAL_STATUS = { IN_STOCK: 1, LEFT: 2, NOT_RECEIVED: 3 } as const

export const SERIAL_STATUS_OPTIONS = [
  { value: String(SERIAL_STATUS.IN_STOCK), label: 'Trong kho' },
  { value: String(SERIAL_STATUS.LEFT), label: 'Đã ra khỏi kho' },
  { value: String(SERIAL_STATUS.NOT_RECEIVED), label: 'Chưa nhập' },
] as const

export function serialStatusTone(status: number): string {
  if (status === SERIAL_STATUS.IN_STOCK) return TONE_CLASS.done
  if (status === SERIAL_STATUS.LEFT) return TONE_CLASS.progress
  return TONE_CLASS.neutral
}
