/** Các hộp nhập của trang tên pháp lý (duoc-CR-862, duoc-CR-863): điện thoại đệm 16px cho ô rộng thêm, tiêu đề canh trái cùng lề với các ô. */
export const LEGAL_DIALOG_CONTENT = 'gap-3 p-4 sm:max-w-xl sm:gap-4 sm:p-6'
export const LEGAL_DIALOG_HEADER = 'gap-1.5 pr-8 text-left'
/** Chân hộp, mọi khổ: hai nút rộng bằng nhau, vừa chữ, dồn về bên phải (anh Được chốt 22/12/2026: không kéo dài nút hết hàng). */
export const LEGAL_DIALOG_FOOTER = 'sticky bottom-0 flex-row flex-wrap justify-end bg-background pt-2 [&>button]:min-w-28'
/** Nhãn ô cỡ nhỏ và mọi ô cùng cao 36px: ô chọn mặc định thấp hơn ô chữ nên hai ô cạnh nhau bị lệch. */
export const LEGAL_DIALOG_FIELD = 'min-w-0 space-y-1.5 [&_[data-slot=label]]:text-[13px] [&_[data-slot=select-trigger]]:!h-9 [&_[role=combobox]]:min-h-9'
/** Một ô của hộp sửa nhiều dòng (các bên, phạm vi; duoc-CR-864): điện thoại nhãn trái, ô phải nên mỗi ô chỉ một hàng 36px; màn rộng nhãn nằm trên ô. */
export const LEGAL_DIALOG_ROW =
  'min-w-0 max-sm:grid max-sm:grid-cols-[5.5rem_minmax(0,1fr)] max-sm:items-center [&_[data-slot=select-trigger]]:!h-9 [&_[role=combobox]]:min-h-9'
/** Chân của hộp sửa nhiều dòng: dính đáy, có vạch ngăn; hai nút như `LEGAL_DIALOG_FOOTER`. Nút *Thêm* đứng cuối danh sách, không nằm ở đây. */
export const LEGAL_DIALOG_LIST_FOOTER = 'sticky bottom-0 z-10 flex-row flex-wrap items-center justify-end rounded-b-xl border-t bg-background px-4 py-3 sm:px-6 [&>button]:min-w-28 max-[360px]:[&>button]:min-w-26 max-[360px]:[&>button]:px-2'
/** Ghép thêm vào `LEGAL_DIALOG_ROW` cho ô nhiều dòng (ghi chú): ở điện thoại nhãn neo theo dòng chữ đầu thay vì canh giữa ô. */
export const LEGAL_DIALOG_ROW_TOP = 'max-sm:items-start max-sm:[&>span]:pt-2'
