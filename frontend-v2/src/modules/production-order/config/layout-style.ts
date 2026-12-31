/**
 * Một chỗ khai bo góc và khoảng cách của Yêu cầu, Đơn hàng sản xuất (chủ dự án 31/12: cho đồng nhất).
 *
 * - Bo góc: thẻ 12 (`Card`), khung bảng và khung con trong thẻ 10 (`rounded-lg`), ô nhập, nút, ô xám, dải nhắc 8 (`rounded-md`),
 *   nhãn trạng thái tròn.
 * - Khoảng cách: 16 giữa thẻ, nhóm ô, khối trong thẻ (`space-y-4`); 12 giữa phần trong một khối (`space-y-3`); 8 giữa các nút.
 * - Icon: 18 ở đầu thẻ, 16 trong nút và dải nhắc, 14 chỉ dùng trong dòng chữ nhỏ.
 */

/** Khung con trong thẻ hay popup; `ACTIVE_PANEL` là khung đang nhập. */
export const PANEL = 'rounded-lg border p-4'
export const ACTIVE_PANEL = 'rounded-lg border border-primary/50 bg-primary/5 p-4'

/**
 * Chồng thẻ của trang chi tiết. Thẻ Trao đổi, Tệp, Lịch sử thao tác là của cả hệ (icon 16, vạch liền), nên chỉnh cho bằng các thẻ khác
 * từ ngoài vào, không sửa bản dùng chung.
 */
export const CARD_STACK =
  'space-y-4 [&_[data-slot=card-header]]:border-dashed [&_[data-slot=card-title]]:gap-2.5 [&_[data-slot=card-title]>svg]:size-4.5 [&_[data-slot=card-title]>svg]:text-card-foreground [&_[data-slot=card-header]>div>div>svg]:size-4.5 [&_[data-slot=card-header]>div>div>svg]:text-card-foreground'

/** Thẻ Lịch sử phê duyệt của cả hệ có đệm riêng và icon đóng khung: đưa về đúng khuôn `FormCard`. */
export const TRAIL_CARD =
  'gap-4 py-4 [&>[data-slot=card-header]]:min-h-9 [&>[data-slot=card-header]]:px-4 [&>[data-slot=card-header]]:pt-0 [&>[data-slot=card-header]]:pb-3 [&>[data-slot=card-content]]:px-4 [&>[data-slot=card-content]]:py-0 [&_[data-slot=card-title]]:text-navy dark:[&_[data-slot=card-title]]:text-foreground [&_[data-slot=card-title]>span:first-child]:contents [&_[data-slot=card-title]>span:first-child>svg]:size-4.5 [&_[data-slot=card-title]>span:first-child>svg]:text-card-foreground [&>[data-slot=card-header]:has([aria-expanded=false])]:border-b-0 [&>[data-slot=card-header]:has([aria-expanded=false])]:pb-0'
