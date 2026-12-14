import { Clock } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'

/**
 * Dòng báo cho người xem biết hệ thống đang đo (duoc-CR-818, plan phase 02 mục 6; Nhân sự và pháp chế rà lời văn trước khi lên prod).
 * Nói đúng những gì máy ghi, không hứa thêm và không bớt: phiên đăng nhập kéo theo thiết bị, trình duyệt, địa chỉ IP.
 */
export function FormulaViewNotice() {
  const [open, setOpen] = useState(false)
  return (
    <div className="space-y-1.5 text-xs text-muted-foreground">
      <p className="flex flex-wrap items-center gap-x-1.5">
        <Clock className="size-3.5 shrink-0" aria-hidden />
        <span>Hệ thống ghi lại bạn mở công thức bản này lúc nào và trong bao lâu, kèm phiên đăng nhập của bạn.</span>
        <Button
          type="button"
          variant="link"
          size="xs"
          className="h-auto p-0 text-xs"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
        >
          {open ? 'Thu gọn' : 'Chi tiết'}
        </Button>
      </p>
      {open && (
        <ul className="list-disc space-y-1 rounded-md border bg-muted/30 py-2 pl-7 pr-3">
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
