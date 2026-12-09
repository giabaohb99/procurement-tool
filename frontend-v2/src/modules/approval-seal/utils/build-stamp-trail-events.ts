import { Ban, Clock, Stamp, Undo2 } from 'lucide-react'

import type { TrailExtraEvent } from '@/modules/approval/components/approval-trail-card'
import { SEAL_STATUS, type SealRequest } from '../types/seal-request'

/**
 * Mốc BƯỚC VĂN THƯ chèn lên đầu Lịch sử phê duyệt, khi luồng duyệt đã xong (duoc-CR-806).
 *
 * Bộ máy duyệt chỉ biết các chặng duyệt, nên nó ghi "đã kết thúc luồng" ngay khi chặng
 * cuối ký — trong khi phiếu còn chờ văn thư đóng dấu. Hàm THUẦN: đọc trạng thái phiếu,
 * trả đúng một mốc (hoặc không mốc nào), bài kiểm chạy thẳng vào luật.
 *
 * - Đã duyệt: đang chờ văn thư — ghi tên văn thư sẽ đóng (bảng Phân công văn thư);
 *   công ty chưa có văn thư thì nói thẳng, đó là lý do phiếu kẹt.
 * - Hoàn thành: văn thư nào đã đóng, lúc nào.
 * - Văn thư trả / từ chối sau khi luồng đã xong: nói đúng kết cục đó.
 */
export function buildStampTrailEvents(request: SealRequest): TrailExtraEvent[] {
  switch (request.status) {
    case SEAL_STATUS.approved: {
      const names = (request.stamp_clerk_names ?? []).join(', ')
      return [
        {
          icon: Clock,
          iconClassName: 'border-amber-200 bg-amber-50 text-amber-700',
          title: 'Đang chờ Văn thư đóng dấu',
          detail: names || 'Chưa phân công văn thư cho công ty này',
        },
      ]
    }
    case SEAL_STATUS.completed:
      return [
        {
          icon: Stamp,
          iconClassName: 'border-emerald-200 bg-emerald-50 text-emerald-700',
          title: `${request.completed_by_name || 'Văn thư'} đã đóng dấu`,
          time: request.completed_at || null,
        },
      ]
    case SEAL_STATUS.returned:
      return [
        {
          icon: Undo2,
          iconClassName: 'border-amber-200 bg-amber-50 text-amber-700',
          title: 'Văn thư đã yêu cầu chỉnh sửa',
        },
      ]
    case SEAL_STATUS.rejected:
      return [
        {
          icon: Ban,
          iconClassName: 'border-red-200 bg-red-50 text-red-700',
          title: 'Văn thư đã từ chối đóng dấu',
          emphasizeBad: true,
        },
      ]
    default:
      return []
  }
}
