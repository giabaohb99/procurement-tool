import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import type { BomSummary } from '../types/bom'
import { todayInVietnam } from './legal-validity'

/**
 * Nhãn thời hạn của bản ĐANG HIỆU LỰC (duoc-CR-918): `expired` = quá ngày *Hiệu lực đến* mà chưa có bản kế tiếp nên máy còn giữ;
 * `upcoming` = chưa tới ngày *Hiệu lực từ*. Ngày cuối vẫn còn hạn. Luật đổi mặc định nằm ở máy chủ (`bom/validity.py`).
 */
export function getBomValidityState(
  bom: Pick<BomSummary, 'status' | 'valid_from' | 'valid_to'>,
  today: string = todayInVietnam(),
): 'expired' | 'upcoming' | null {
  if (bom.status !== BOM_STATUS_CODE.ACTIVE) return null
  if (bom.valid_to && bom.valid_to.slice(0, 10) < today) return 'expired'
  if (bom.valid_from && bom.valid_from.slice(0, 10) > today) return 'upcoming'
  return null
}
