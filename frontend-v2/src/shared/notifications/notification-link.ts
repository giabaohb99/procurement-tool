/**
 * Đổi đường dẫn trong thông báo sang đường dẫn của app này.
 *
 * Backend sinh ra HAI kiểu link, vì nó phục vụ cả hai giao diện:
 *
 *  1. **Kiểu cũ** — `/purchase-orders/12`, từ thời app `frontend/`. Bản v2 gom
 *     màn hình theo phân hệ nên phải dịch qua `/procurement/purchase-orders/12`.
 *  2. **Kiểu v2 sẵn** — `/document/documents/273`. Phân hệ nào dựng thẳng trên
 *     v2 (Văn thư) thì backend ghi luôn đường dẫn v2.
 *
 * ⚠️ Trước 20/08/2026 hàm này **chỉ biết kiểu 1**. Nhánh "link v2 thì giữ
 * nguyên" so với đúng sáu đích trong `PREFIX_MAP`, nên `/document/documents/273`
 * rơi xuống cuối và trả `null` — bấm vào thông báo **không đi đâu cả**. Hai thư
 * duy nhất của phân hệ Văn thư đều dính: "Bản nháp cần xử lý" (pháp nhân con
 * nhận bản clone) và "Cần rà lại" (bản gốc lên phiên bản mới). Nghĩa là toàn bộ
 * đường báo việc của luồng clone gãy ở bước cuối cùng.
 *
 * Màn hình nào v2 chưa có thì vẫn trả `null` — chỗ gọi đánh dấu đã đọc nhưng
 * không điều hướng, thà đứng yên còn hơn quăng người dùng vào trang trắng.
 * (Mẻ nhập đã có màn từ Đ-13a nên nay dịch được sang `/system/imports`.)
 */
const PREFIX_MAP: [from: string, to: string][] = [
  ['/purchase-requests', '/procurement/purchase-requests'],
  ['/purchase-orders', '/procurement/purchase-orders'],
  ['/survey-requests', '/procurement/survey-requests'],
  ['/surveys', '/procurement/surveys'],
  ['/suppliers', '/production/suppliers'],
  ['/employees', '/hr/employees'],
  //  Phiếu hỗ trợ: backend ghi `/tickets/12`, v2 gom vào phân hệ Hỗ trợ.
  ['/tickets', '/support/tickets'],
  //  Mẻ nhập: backend ghi `/import-batches/12` (import_tool/tasks.py), v2 đặt ở
  //  phân hệ Quản trị. Trước Đ-13a màn này chưa có nên link rơi xuống `null`.
  ['/import-batches', '/system/imports'],
  //  Chuông hợp đồng (thường và gia công, bao-CR-818): backend ghi `/contracts/{id}` (alert/controller.py). v2 chỉ có MỘT màn Hợp
  //  đồng, ở phân hệ Sản xuất, gác bằng `contract` nên Thu mua lẫn phòng Sản xuất cùng mở được; trước đây link này trả `null`.
  ['/contracts', '/production/contracts'],
]

/**
 * Tiền tố của các phân hệ v2 — link bắt đầu bằng một trong số này là đã đúng
 * dạng, đi thẳng.
 *
 * Danh sách này phải phủ mọi phân hệ đang bật trong `module-registry`; có bài
 * kiểm canh chuyện đó, thêm phân hệ mà quên thêm vào đây là test đỏ.
 */
const V2_PREFIXES = [
  '/accounting',
  '/ai-skill',
  '/appearance',
  '/approval',
  '/approval-seal',
  '/assistant',
  '/customer',
  '/dego-coffee',
  '/document',
  '/dossier',
  '/finance',
  '/forum',
  '/hr',
  '/inventory',
  //  Trang cá nhân (duoc-CR-761): chuông "ca được xếp / đổi" ghi `/me`. Không phải phân hệ nhưng là route v2 thật;
  //  `quickProps` so ranh giới nên `/media` hay `/members` không lọt vào đây.
  '/me',
  '/procurement',
  '/production',
  '/project',
  '/report',
  '/sales',
  '/support',
  '/system',
  '/vehicle-booking',
  '/whats-new',
]

/**
 * Đường dẫn v1 mà v2 KHÔNG có màn tương ứng — dịch thẳng về màn thay thế,
 * xét TRƯỚC bảng tiền tố (bảng đó dịch `/survey-requests/9/process` thành
 * `/procurement/survey-requests/9/process` — một route không tồn tại, bấm
 * thông báo là ăn 404; lỗi QA 29/08).
 *
 * `/process`: màn "Xử lý khảo sát" của bản cũ đã gộp vào chi tiết YCBG.
 */
const LEGACY_REWRITES: [pattern: RegExp, to: string][] = [
  [/^\/survey-requests\/(\d+)\/process$/, '/procurement/survey-requests/$1'],
]

/** Link có nằm trong nhánh của tiền tố này không (`/document` khớp `/document/x`). */
function quickProps(link: string, prefix: string): boolean {
  return link === prefix || link.startsWith(`${prefix}/`) || link.startsWith(`${prefix}?`)
}

export function toAppPath(link: string): string | null {
  if (!link) return null

  for (const [pattern, to] of LEGACY_REWRITES) {
    if (pattern.test(link)) return link.replace(pattern, to)
  }

  //  Đã là đường dẫn v2 thì giữ nguyên. Xét TRƯỚC bảng dịch: `/procurement/...`
  //  vừa là đích của bảng dịch vừa là tiền tố phân hệ, xét sau thì thừa một vòng.
  if (V2_PREFIXES.some((prefix) => quickProps(link, prefix))) return link

  for (const [from, to] of PREFIX_MAP) {
    if (quickProps(link, from)) return to + link.slice(from.length)
  }
  return null
}

export { V2_PREFIXES }
