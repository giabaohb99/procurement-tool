import type { LucideIcon } from 'lucide-react'
import type { ComponentType } from 'react'
import type { RouteObject } from 'react-router-dom'

import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'

/** Một mục trong menu trái của module. */
export interface ModuleNavItem {
  label: string
  /** Đường dẫn tuyệt đối. */
  path: string
  /** Biểu tượng của mục menu. Với mục con trong submenu thì icon là tùy chọn. */
  icon?: LucideIcon
  /** Thiếu quyền trên entity này thì ẩn mục. Bỏ trống = luôn hiện. */
  entity?: PermissionEntity
  /**
   * Mục gom NHIỀU màn con dùng khóa khác nhau — hiện khi có quyền trên **bất kỳ**
   * khóa nào trong đây, rồi để chính trang tự ẩn phần không được xem.
   *
   * Sinh ra cho "Thiết lập văn bản": một mục menu chứa bốn tab chạy trên bốn
   * khóa (`doc_type` · `doc_template` · `security_level` · `external_party`).
   * Gác bằng một khóa duy nhất thì người chỉ giữ *Đơn vị gửi nhận* không vào nổi
   * trang chứa đúng tab của mình, còn người có khóa gác mà thiếu khóa của tab
   * thì vào được rồi bấm tab ăn 403 (CR-157).
   *
   * Khai cùng `entity` thì `entity` được xét trước.
   */
  entities?: PermissionEntity[]
  /**
   * Với mục khai `entities` + `manage`: các khóa chỉ cần **ĐỌC** là đủ mở mục (không cần create/write/delete).
   * Sinh ra cho "Thiết lập văn bản": người chỉ ĐỌC được mẫu hợp đồng lao động vẫn vào xem mẫu (duoc-CR-629b).
   */
  readEntities?: PermissionEntity[]
  /**
   * **Hiện thêm khi ĐỌC được một trong các khóa này**, dù luật chính (`manage` /
   * `action`) không đạt — với điều kiện vẫn ĐỌC được `entity` chính. Nó chỉ nới
   * mức quyền, không mở màn cho người ngoài: chỉ có khóa phụ mà không đọc được
   * `entity` thì vẫn ẩn (trang gọi API của `entity` ngay khi mở).
   *
   * Sinh ra cho mục "Cấu hình" của Tra cứu thị trường: hai danh mục trong đó cần
   * QUẢN LÝ `customs_price`, danh mục thứ ba chỉ cần ĐỌC `customs_regulation`.
   * `entities` không nói được hai mức quyền khác nhau trên hai khóa.
   */
  alsoReadable?: PermissionEntity[]
  /** Kiểm tra đúng hành động này trên entity (`read`, `create`, `write`, ...). */
  action?: PermissionAction
  /** Mục quản lý (danh mục, hệ thống): yêu cầu quyền quản lý (`write` | `create` | `delete`). */
  manage?: boolean
  /**
   * **Khóa báo cáo phải được GÁN XEM** (`ReportKey` backend, qua `report_keys`
   * của `/auth/me`) — xét SAU luật quyền tĩnh ở trên (gác KÉP). Thiếu ít nhất
   * một khóa trong đây ở `NavContext.reportKeys` thì ẩn, dù `entity`/`entities`
   * đã đạt. Ngược với mục không khai `entity` (mặc định MỞ): mục không khai
   * `reportKeys` thì không bị luật này đụng tới; còn mục CÓ khai mà
   * `ctx.reportKeys` thiếu/rỗng/không chứa khóa nào thì luôn ẨN (fail-closed) —
   * đúng chốt "chưa gán = đóng" của phân hệ Báo cáo.
   *
   * Sinh ra cho phân hệ Báo cáo (02/10/2026): một người có thể đọc được entity
   * gốc (vd `purchase_request`) nhưng KHÔNG được giao xem báo cáo tương ứng —
   * hai quyền tách biệt theo thiết kế, `entity` không nói được điều đó.
   */
  reportKeys?: readonly number[]
  /**
   * **Chỉ hiện với ĐIỀU PHỐI VIÊN hoặc TÀI XẾ.** Ngoài luật quyền thường (`entity`),
   * mục còn đòi: có `approve` trên `entity` (điều phối viên) HOẶC là tài xế
   * (`NavContext.isDriver`). Sinh ra cho *"Chuyến của tôi"* (Đặt xe): người đặt xe
   * cũng có `vehicle_booking.write` (phạm vi `own`) nên chỉ gác bằng quyền là họ
   * vẫn thấy mục vốn chỉ dành cho người nhận điều phối chuyến.
   */
  requireDispatchOrDriver?: boolean
  /**
   * **Phải ĐỌC được TẤT CẢ các khóa này**, xét SAU luật quyền ở trên (gác thêm, không nới). `entities` là *một trong các
   * khóa*, còn đây là *đủ các khóa*. Sinh ra cho màn *Mã chưa có đơn vị* của Kho (plan 261224 gợi ý đơn vị): cần `stock.read`
   * VÀ `product.read`. Gác bằng một mình `product.read` thì vai Nhân sự của mọi nhân viên thấy phân hệ Kho.
   */
  requireRead?: PermissionEntity[]
  /** Chỉ sáng khi khớp CHÍNH XÁC path (dùng cho mục Tổng quan của module). */
  end?: boolean
  /**
   * **Còn sáng khi đang ở những đường này nữa.** Dùng cho mục menu gom nhiều màn
   * có ĐƯỜNG DẪN RIÊNG (khác `entities`, vốn dành cho nhiều khóa quyền trên cùng
   * một đường).
   *
   * Sinh ra cho cụm *Nghỉ phép* (04/09/2026): năm màn giữ nguyên năm đường cũ —
   * link trong thư báo việc duyệt trỏ thẳng `/hr/leave-requests/{id}` — nhưng
   * menu chỉ còn một mục, chuyển qua lại bằng thanh tab trong trang. Không khai
   * đây thì mở "Lịch nghỉ" xong cả menu trái tối om, không mục nào sáng.
   */
  matchPaths?: string[]
  /**
   * **Không vẽ trên menu trái**, nhưng vẫn là một mục khai báo đầy đủ.
   *
   * Vẫn tính trong `canAccessRoute` (gõ thẳng URL màn không có quyền vẫn bị chặn
   * tử tế) và trong `canOpenModule`. Dùng khi nhiều màn gom về một mục menu:
   * mục gom mang `matchPaths`, các màn con mang `hidden` để GIỮ NGUYÊN khóa
   * quyền riêng của từng màn — bỏ hẳn chúng đi thì `/hr/leave-types` không còn
   * mục nào khớp và rơi về nhánh "cho xem", tức mất chốt gác phía giao diện.
   */
  hidden?: boolean
  /**
   * **Không vẽ trên menu khi người dùng ĐỌC ĐƯỢC bất kỳ khóa nào trong danh sách** (bao-CR-810 phần B, A1 chốt 14/12/2026).
   * Giống `hidden` nhưng theo người: mục vẫn giữ khóa quyền cho `canAccessRoute`, chỉ thôi hiện trên menu trái, ô tìm màn
   * và lựa chọn trang đầu. Sinh ra cho nhóm *Tồn theo Thu mua* của Kho (chỉ hiện với người có `inventory` mà không có
   * `stock`); nhóm đó gỡ 21/12/2026 nên hiện chưa mục nào dùng, cơ chế giữ lại kèm bài kiểm. Xem `isNavItemHidden`.
   */
  hiddenWhenReadable?: PermissionEntity[]
  /**
   * **Mục ẩn ghi TÊN MÌNH làm cấp cuối của breadcrumb** (chỉ có nghĩa khi đi cùng `hidden`, ở mục con).
   *
   * Mặc định một mục ẩn được gom qua `matchPaths` thì breadcrumb ghi tên mục ĐANG SÁNG bên trái (bốn thẻ ẩn của Tra
   * cứu thị trường, Lô xuất của tôi... dựa vào luật đó). Bật cờ này thì khi URL đứng ĐÚNG đường của mục, breadcrumb
   * thêm một cấp nữa sau mục đang sáng: "Giá nguyên vật liệu sản xuất › Bảng giá VTBB › Báo giá VTBB" (duoc-CR-784,
   * khớp v1). Mục đang sáng thành link quay về; tiêu đề trang trùng tên mục vẫn tự ẩn như cũ.
   */
  breadcrumbOwnLabel?: boolean
  /**
   * **Đường dẫn phụ trỏ sang phân hệ KHÁC.** Mục vẫn nằm trong menu phân hệ này
   * nhưng `path` nằm ngoài `module.path`, bấm vào là chuyển hẳn sang phân hệ kia.
   *
   * Sinh ra cho Thu mua (31/08/2026): người mua hàng tra công nợ và lên đề nghị
   * thanh toán suốt ngày, bắt họ quay ra màn chọn phân hệ rồi vào Tài chính là
   * thừa hai cú bấm cho việc làm mỗi ngày.
   *
   * Hai chỗ CỐ Ý xử khác mục thường:
   * - `module-registry.test.ts` bỏ qua nó ở khẳng định "mục menu nằm trong đường
   *   dẫn của chính phân hệ", nhưng đổi lại bắt path phải trỏ vào một phân hệ có
   *   thật trong bảng đăng ký — gõ sai đường dẫn thì test đỏ chứ không ra 404.
   * - `canOpenModule` KHÔNG đếm nó: người chỉ có `payable.read` mà thấy thẻ Thu
   *   mua mở, vào trong rỗng tuếch thì đúng lại lỗi ngày 27/08.
   */
  crossModule?: boolean
  /**
   * Tiêu đề nhóm trên menu trái (vd "Danh mục", "Nghiệp vụ"). Các mục cùng chuỗi
   * này gom lại dưới một tiêu đề. Bỏ trống = đứng riêng ở đầu menu, không tiêu đề; mục bỏ trống khai SAU một
   * nhóm thì thành khối không tiêu đề ngay tại chỗ khai (xem `app/layouts/build-nav-sections.ts`).
   */
  group?: string
  /**
   * Huy hiệu nhỏ ở cuối dòng menu — dùng cho những mục có **số việc đang chờ**
   * (vd "Chờ tôi duyệt"). Là một COMPONENT chứ không phải con số, vì con số phải
   * hỏi máy chủ mà `routes.tsx` chỉ là bảng khai báo tĩnh: component tự gọi hook
   * của phân hệ mình và tự ẩn khi không có việc nào.
   *
   * Đừng dùng nó cho nhãn tĩnh kiểu "Mới" — menu đầy huy hiệu thì cái nào cũng
   * hết nổi bật, mà mục đích của nó đúng là để nổi bật.
   */
  badge?: ComponentType
  /** Các mục con tạo thành submenu sổ xuống trong thanh bên. */
  children?: ModuleNavItem[]
  /**
   * Khai trên mục CHA có `children`: đang đứng ở một mục con mà bấm sang mục con
   * khác thì **giữ nguyên query string**.
   *
   * Sinh ra cho Tra cứu thị trường: các mục con (danh sách · biểu đồ · so sánh…)
   * dùng CHUNG một bộ lọc nằm trên URL — đổi mục mà mất bộ lọc là phải gõ lại từ
   * đầu. Bấm từ chỗ khác vào thì không mang theo gì (query của màn khác vô nghĩa).
   */
  keepSearch?: boolean
  /**
   * Khai trên mục CHA có `children`: thanh bên vẽ nó thành **một dòng**, không sổ xuống — bấm vào mở mục con ĐẦU
   * TIÊN người đó được phép, dòng sáng khi đang ở bất kỳ mục con nào. Mục con hiện thành **dải tab** ở đầu từng màn
   * (trang tự dựng dải đó, đọc `visibleNavChildren`), nên luật quyền vẫn khai MỘT chỗ ở đây và vẫn là hàng rào route.
   *
   * Sinh ra cho cụm Thiết lập của Nhân sự (duoc-CR-754): sáu màn cấu hình sổ xuống chiếm cả nửa menu.
   */
  childrenAsTabs?: boolean
}

/**
 * Hợp đồng mà MỌI module ERP phải khai báo (file `modules/<ten>/routes.tsx`).
 * Thêm module = tạo thư mục + thêm 1 dòng vào `module-registry.ts`; màn chọn
 * phân hệ và thanh điều hướng tự cập nhật theo, không phải sửa gì thêm.
 */
export interface ErpModule {
  /** Định danh duy nhất, kebab-case — trùng tên thư mục. */
  id: string
  /** Nhãn tiếng Việt hiện trên thẻ và header. */
  title: string
  /** Mô tả ngắn hiện dưới tên ở màn chọn phân hệ. */
  description: string
  icon: LucideIcon
  /** Đường dẫn gốc; cũng dùng để xác định module đang mở. */
  path: string
  /**
   * **Đường gốc PHỤ** — URL bắt đầu bằng một trong các đường này cũng thuộc phân hệ này (menu trái, chốt quyền,
   * thanh trên đều theo phân hệ này).
   *
   * Sinh ra cho phân hệ AI (bao-CR-696, 30/10/2026): gộp hai phân hệ cũ *Trợ lý AI* (`/assistant`) và *Kho skill AI*
   * (`/ai-skill`) làm một mà GIỮ NGUYÊN route cũ — link trong thông báo, dấu trang, bài HDSD đều trỏ vào hai tiền tố
   * đó. Mục menu được nằm dưới `path` HOẶC một đường phụ (bài kiểm ở `module-registry.test.ts`), và đường phụ không
   * được trùng `path`/đường phụ của phân hệ khác.
   */
  extraPaths?: string[]
  /**
   * Class Tailwind tô ô icon trên thẻ chọn phân hệ. Mỗi phân hệ một màu để nhận
   * ra bằng mắt thay vì phải đọc chữ.
   *
   * Khuôn bắt buộc: **`bg-<màu>-500/10 text-<màu>-600 dark:text-<màu>-400`**.
   *
   * ⚠️ Nền phải là màu ĐẬM PHA ALPHA (`-500/10`), KHÔNG được dùng bậc nhạt đặc
   * (`bg-rose-50`). Bậc nhạt có độ sáng 96–98% nên nó trắng ở MỌI chế độ nền —
   * bật nền tối là 20 ô icon thành 20 mảng trắng chóe trên trang tối (lỗi thấy
   * được 27/08/2026). Alpha thì lộ nền phía sau nên tự đúng ở cả hai chế độ.
   * Chữ cũng phải có biến thể `dark:` vì bậc 600 quá tối trên nền tối.
   *
   * Màu này CỐ Ý không đi theo bảng màu người dùng chọn: nó là dấu chỉ đường
   * (Nhân sự = hồng, Thu mua = xanh lơ...), suy ra từ bảng màu thì cả 20 phân hệ
   * chung một sắc và mất luôn tác dụng nhận diện.
   *
   * Có test canh khuôn này ở `module-registry.test.ts`.
   */
  accent: string
  /**
   * Bật/tắt cả phân hệ. `false` = không hiện trên màn chọn phân hệ, không đăng ký
   * route (vào thẳng URL cũng ra 404). Dùng để giữ sẵn khung phân hệ chưa tới lượt
   * làm mà không phải xóa code — bật lại chỉ cần đổi một chữ.
   */
  enabled: boolean
  /**
   * Entity phân quyền để ẩn/hiện cả module. Người dùng không có quyền nào trên
   * entity này thì không thấy phân hệ đó. Bỏ trống = ai cũng thấy.
   */
  entity?: PermissionEntity
  /**
   * KHÔNG dựng thẻ trên màn chọn phân hệ, nhưng vẫn đăng ký route như thường.
   *
   * Dành cho thứ không phải phân hệ NGHIỆP VỤ mà là tiện ích của chính người
   * đang đăng nhập — *Giao diện*, *Hướng dẫn sử dụng*. Lối vào của chúng nằm
   * trong popover ảnh đại diện (`app/layouts/user-menu.tsx`), đúng chỗ người ta
   * đi tìm thiết lập cá nhân; để thêm một thẻ ngoài lưới là nói cùng một điều ở
   * hai nơi, mà lưới thì dành cho "hôm nay tôi vào đây làm việc gì".
   *
   * ⚠️ **Khác `enabled: false`.** `enabled: false` gỡ luôn route (vào thẳng URL
   * ra 404); cờ này CHỈ giấu cái thẻ. Dùng nhầm là mục *Tuỳ chỉnh giao diện*
   * trong popover bấm vào ra trang trắng.
   */
  hiddenFromLauncher?: boolean
  /**
   * Phân hệ nằm ở APP KHÁC (vd Trung tâm Hướng dẫn sử dụng chạy riêng cổng
   * 8082): ô trên màn chọn phân hệ mở tab mới thay vì điều hướng nội bộ.
   *
   * Là HÀM chứ không phải chuỗi vì địa chỉ có thể phải kèm token bàn giao phiên,
   * mà token thì đổi theo lần đăng nhập. Module dạng này khai `path: ''`,
   * `nav: []`, `routes: []` và bị loại khỏi router.
   */
  externalUrl?: () => string
  /**
   * Phân hệ TỰ MANG KHUNG riêng thay vì dùng `ModuleLayout` (sidebar nghiệp vụ).
   * Route của nó gắn thẳng dưới `ProtectedRoute`, và `routes.tsx` của phân hệ
   * phải tự khai layout + `errorElement` cho nhánh của mình.
   *
   * Sinh ra cho Diễn đàn (QĐ-D6): mạng nội bộ một cột kiểu bảng tin, sidebar
   * chứng từ không có nghĩa ở đó.
   */
  customLayout?: boolean
  /** Tab điều hướng bên trong module. */
  nav: ModuleNavItem[]
  /** Route con, gắn vào bên trong `AppLayout`. */
  routes: RouteObject[]
}
