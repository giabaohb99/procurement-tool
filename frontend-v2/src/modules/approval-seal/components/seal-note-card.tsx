import { NotebookPen } from 'lucide-react'

import { Card } from '@/shared/ui/card'
import type { SealRequest } from '../types/seal-request'
import { SealSectionHeader } from './seal-section-header'

/**
 * Thẻ **GHI CHÚ NGƯỜI GỬI** của phiếu đóng dấu — đứng ở CỘT TRÁI, ngay dưới Chứng từ &
 * Tài liệu đính kèm (duoc-CR-806, 09/12/2026, theo phản hồi người dùng trên deverp).
 *
 * Lịch sử chỗ đứng: 22/09/2026 dời sang cuối cột phải với lý do người đọc ghi chú là
 * người sắp quyết định; thực tế thẻ rơi xuống tận góc dưới cột phải, người duyệt đọc
 * xong chứng từ không thấy lời dặn kèm. Đừng dời lại sang cột phải.
 *
 * Tách khỏi `SealDetailBody` chứ không truyền cờ ẩn/hiện: thân phiếu và cột phải
 * là hai chỗ gọi khác nhau, mà một thẻ thì chỉ nên có một chủ.
 */
export function SealNoteCard({ request }: { request: SealRequest }) {
  //  Chỉ hiện khi ghi chú CÓ NỘI DUNG THẬT — `.trim()` để ô toàn khoảng trắng /
  //  xuống dòng cũng coi như rỗng, không dựng khung trống.
  if (!request.note?.trim()) return null

  return (
    <Card className="flex flex-col gap-4 p-5">
      <SealSectionHeader
        icon={NotebookPen}
        title="Ghi chú người gửi"
        iconColor="text-amber-600 dark:text-amber-400"
      />
      {/*  `whitespace-pre-wrap` giữ nguyên xuống dòng người ta gõ; ở cột hẹp
          380px thì `break-words` lo phần đường dẫn tệp / số dài không có khoảng
          trắng — không có nó thì một chuỗi dài đẩy cả thẻ tràn ra ngoài. */}
      <p className="whitespace-pre-wrap break-words text-sm leading-relaxed text-foreground">
        {request.note}
      </p>
    </Card>
  )
}
