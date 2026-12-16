import { Eye } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'

/**
 * Dòng báo cho người xem biết hệ thống đang đo (duoc-CR-818, plan phase 02 mục 6; Nhân sự và pháp chế rà lời văn trước khi lên prod).
 * Làm lại thành thẻ thông tin nổi rõ ở duoc-CR-836. Nói đúng những gì máy ghi, không hứa thêm và không bớt: phiên đăng nhập kéo theo thiết bị, trình duyệt, địa chỉ IP.
 */
export function FormulaViewNotice() {
  const [open, setOpen] = useState(false)
  return (
    <div className="space-y-2 rounded-md border border-info/30 bg-info/10 px-3 py-2 text-xs text-foreground">
      <div className="flex items-start gap-2">
        <Eye className="mt-0.5 size-4 shrink-0 text-info" aria-hidden />
        <p className="min-w-0 flex-1 leading-relaxed">Lượt xem công thức của bạn được ghi lại (giờ mở, thời gian xem) để kiểm soát bảo mật.</p>
        <Button type="button" variant="outline" size="xs" className="shrink-0 bg-background" aria-expanded={open} onClick={() => setOpen((v) => !v)}>
          {open ? 'Thu gọn' : 'Chi tiết'}
        </Button>
      </div>
      {open && (
        <ul className="list-disc space-y-1 rounded-md border bg-background/70 py-2 pl-7 pr-3 text-foreground/80">
          <li>
            Khi bạn mở công thức của một bản định mức, hệ thống ghi lại: <strong>bản nào, lúc bạn mở, thời gian bản đó hiện trên
            màn hình và thời gian bạn đang thao tác</strong>, kèm <strong>phiên đăng nhập</strong> của bạn (qua đó biết thiết bị,
            trình duyệt và địa chỉ IP đã ghi khi bạn đăng nhập).
          </li>
          <li>Hệ thống <strong>không</strong> ghi bạn xem dòng nào, không chụp màn hình, không ghi nội dung bạn gõ.</li>
          <li>
            <strong>Mục đích:</strong> bảo vệ bí mật công thức của công ty. Số liệu <strong>không</strong> dùng để đánh giá năng
            suất làm việc.
          </li>
          <li>
            <strong>Ai xem được:</strong> quản trị hệ thống và người có quyền duyệt định mức (người duyệt cũng được ghi như mọi
            người). Số liệu là <strong>số tham khảo, không phải bằng chứng</strong>: số đo chỉ là cận trên của thời gian hoạt động
            mà máy chủ chấp nhận, dùng để người duyệt hỏi lại khi cần, không dùng một mình để kết luận hay xử lý ai.
          </li>
          <li>
            <strong>Thời gian lưu:</strong> 500 ngày, sau đó tự xóa. Muốn xem số liệu về mình, liên hệ phòng Nhân sự.
          </li>
        </ul>
      )}
    </div>
  )
}
