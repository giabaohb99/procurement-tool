import { Eye } from 'lucide-react'
import { useState } from 'react'

/**
 * Dòng báo cho người xem biết hệ thống đang đo (duoc-CR-818, plan phase 02 mục 6; Nhân sự và pháp chế rà lời văn trước khi lên prod).
 * duoc-CR-836: làm lại thành một dòng nhỏ mờ có biểu tượng (hướng B, anh Được chốt 16/12/2026), chi tiết bấm mới mở. Nói đúng những gì máy ghi, không hứa thêm và không bớt: phiên đăng nhập kéo theo thiết bị, trình duyệt, địa chỉ IP.
 */
export function FormulaViewNotice() {
  const [open, setOpen] = useState(false)
  return (
    <div className="space-y-1.5 text-[11px] text-muted-foreground">
      {/*  Hướng B (anh Được chốt 16/12/2026): không dựng banner nổi giữa trang, chỉ một dòng nhỏ mờ có biểu tượng; bấm Chi tiết mới mở giải thích đầy đủ. */}
      <div className="flex items-start gap-1.5 leading-4">
        <Eye className="mt-px size-3.5 shrink-0" aria-hidden />
        <p className="min-w-0">
          Lượt xem công thức của bạn được ghi lại (giờ mở, thời gian xem).{' '}
          <button type="button" className="font-medium text-primary hover:underline max-md:-my-2 max-md:px-1 max-md:py-2" aria-expanded={open} onClick={() => setOpen((v) => !v)}>
            {open ? 'Thu gọn' : 'Chi tiết'}
          </button>
        </p>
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
