import type { ErpModule, ModuleNavItem } from '@/app/router/module-definition'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'

/** Đúng chữ ký của `can` từ `usePermission()`. */
export type CanFn = (entity: PermissionEntity, action: PermissionAction) => boolean

/**
 * Bối cảnh RUNTIME cho luật hiển thị mà quyền tĩnh không nói được.
 *
 * Hiện chỉ có `isDriver`: người đặt xe và tài xế đều có `vehicle_booking.write`,
 * nên phân biệt "là tài xế" phải dựa vào hồ sơ (`AuthUser.is_driver`), không dựa
 * vào ma trận quyền. Bỏ trống thì luật `requireDispatchOrDriver` chỉ còn xét
 * quyền `approve` (điều phối viên) — an toàn cho các nơi gọi chưa truyền bối cảnh.
 */
export interface NavContext {
  isDriver?: boolean
  /**
   * Khóa các báo cáo được GÁN xem (`ReportKey` backend, đọc từ `report_keys`
   * của `/auth/me` qua `useNavContext`) — dùng cho `ModuleNavItem.reportKeys`.
   * Bỏ trống/`undefined` = không được gán báo cáo nào (fail-closed, khác hẳn
   * `isDriver` ở trên — mục không khai `entity` là mặc định MỞ, nhưng mục khai
   * `reportKeys` mà ctx thiếu/rỗng thì luôn ẨN).
   */
  reportKeys?: readonly number[]
}

/**
 * Kiểm tra quyền quản lý danh mục / hệ thống (yêu cầu ít nhất 1 trong 3 quyền: tạo, sửa, xóa).
 * Quyền `read` thuần túy chỉ dùng để đổ dropdown trên form, không cho hiện menu quản lý danh mục.
 */
export function canManageEntity(entity: PermissionEntity, can: CanFn): boolean {
  return can(entity, 'create') || can(entity, 'write') || can(entity, 'delete')
}

/**
 * Lọc mục thanh bên theo quyền:
 * - khai `action` -> hỏi đúng hành động đó;
 * - khai `manage: true` -> hỏi `canManageEntity`;
 * - còn lại -> hỏi `read`.
 *
 * ⚠️ **Mục KHÔNG khai `entity` thì luôn hiện** — đó là chủ ý, không phải sót.
 * Có những mục dành cho người NGOÀI phân hệ. Rõ nhất là *"Chờ tôi duyệt"* của
 * phân hệ Văn bản: người duyệt trong luồng thường **không có vai trò nào** ở Văn
 * bản, và backend đã mở đúng khe đó (`doc_reader` trong `document/controller.py`).
 *
 * Cũng vì vậy `canOpenModule` **không hỏi mỗi `module.entity`**. Trước 22/08/2026
 * màn chọn phân hệ chỉ xét `module.entity`, nên `DEMO_MANAGER` — người ký ở ba
 * trong bốn chặng của luồng ban hành — thấy ô **Văn bản** đeo ổ khóa. Chuông báo
 * 6 việc chờ mà bấm vào phân hệ không được: khe mở cho họ nằm ngay bên trong,
 * nhưng cửa ngoài đã đóng. Ngoại lệ viết cho đúng nhóm người đó thành mã chết.
 *
 * Dùng CHUNG một luật với `ModuleSidebar` — hai nơi tự tính riêng là sớm muộn
 * lại lệch nhau đúng kiểu trên.
 */
export function visibleNavItems(module: ErpModule, can: CanFn, ctx: NavContext = {}) {
  return module.nav
    .filter((item) => itemAllowed(item, can, ctx))
    .map((item) => {
      if (!item.children?.length) return item
      const visibleChildren = item.children.filter((child) => itemAllowed(child, can, ctx))
      return { ...item, children: visibleChildren }
    })
    .filter((item) => {
      if (item.children && item.children.length === 0) {
        return false
      }
      return true
    })
}

/**
 * Các mục con người này được phép thấy của MỘT mục menu, giữ thứ tự khai báo — cùng luật với `visibleNavItems`.
 * Dùng cho dải tab của mục `childrenAsTabs`: trang dựng tab từ đây để không chép luật quyền lần thứ hai.
 */
export function visibleNavChildren(item: ModuleNavItem, can: CanFn, ctx: NavContext = {}): ModuleNavItem[] {
  return (item.children ?? []).filter((child) => !child.hidden && itemAllowed(child, can, ctx))
}

/**
 * Đường mở ra khi đi tới một mục menu từ chỗ không phải menu trái: cấp mục menu trên breadcrumb, và màn đáp xuống khi
 * vào phân hệ (`firstAccessibleNavPath`).
 *
 * Mục thường: chính `item.path`. Mục cha có `children` KHÁC KHÓA nhau (bao-CR-792, cụm Giá nguyên vật liệu sản xuất —
 * mỗi màn một khóa): `item.path` là màn con đầu tiên KHAI BÁO, người không có quyền màn đó mà bấm vào là gặp trang cấm.
 * Khi không mục con nào người này xem được nằm ở đúng `item.path` thì trả mục con ĐẦU TIÊN họ xem được — cùng đích với
 * cú bấm mục cha ở menu trái (`module-sidebar.tsx` đi tới mục con đầu của danh sách đã lọc quyền).
 */
export function navItemLandingPath(item: ModuleNavItem, can: CanFn, ctx: NavContext = {}): string {
  const children = visibleNavChildren(item, can, ctx)
  if (children.length === 0 || children.some((child) => child.path === item.path)) return item.path
  return children[0].path
}

/**
 * Mục có bị giấu khỏi menu (menu trái, ô tìm màn, trang đầu) với người này không: `hidden` cố định, hoặc người đọc được
 * một khóa trong `hiddenWhenReadable`. Chốt quyền của route KHÔNG đổi theo hàm này.
 */
export function isNavItemHidden(item: ModuleNavItem, can: CanFn): boolean {
  return Boolean(item.hidden) || Boolean(item.hiddenWhenReadable?.some((entity) => can(entity, 'read')))
}

export function canOpenModule(module: ErpModule, can: CanFn, ctx: NavContext = {}) {
  //  ⚠️ Phân hệ LINK RA NGOÀI luôn mở. Nó không có mục menu nào theo đúng bản
  //  chất (`nav: []` — màn hình nằm ở app khác), nên đo bằng "còn mục nào hiện
  //  không" là ra 0 với MỌI người và thẻ đeo ổ khóa vĩnh viễn — kể cả admin.
  //
  //  Đúng cái đã xảy ra với **Hướng dẫn sử dụng**: tài liệu dùng hệ thống, khu
  //  người dùng của nó vốn CÔNG KHAI (xem `modules/help/routes.tsx`), mà không
  //  ai bấm vào được. `ModuleCard` thì đã có sẵn nhánh `ready && externalUrl` để
  //  vẽ biểu tượng mở-tab-mới — nhánh đó là mã chết cho tới hôm nay, bằng chứng
  //  là ý định vốn phải mở (25/08/2026).
  if (module.externalUrl) return true

  //  Đường dẫn phụ (`crossModule`) KHÔNG tính: nó chỉ là lối tắt sang phân hệ
  //  khác, mở được nó không có nghĩa là có việc để làm ở phân hệ này. Đếm cả nó
  //  thì người chỉ có `payable.read` thấy thẻ Thu mua mở rồi vào trong trống
  //  trơn — đúng lỗi đã vá ngày 27/08/2026.
  return visibleNavItems(module, can, ctx).filter((item) => !item.crossModule).length > 0
}

/** Quyền cho MỘT khóa theo `action` | `manage` | `read` của mục. */
function entityAllowed(item: ModuleNavItem, entity: PermissionEntity, can: CanFn): boolean {
  if (item.action) return can(entity, item.action)
  if (item.manage) return canManageEntity(entity, can)
  return can(entity, 'read')
}

/** Áp đúng luật hiển thị của `visibleNavItems` cho MỘT mục — dùng lại cho cả menu lẫn route. */
function itemAllowed(item: ModuleNavItem, can: CanFn, ctx: NavContext = {}): boolean {
  // Mục có danh sách con: được phép hiện nếu CÓ ÍT NHẤT MỘT mục con được phép.
  if (item.children?.length) {
    return item.children.some((child) => itemAllowed(child, can, ctx))
  }

  //  Luật quyền tĩnh trước.
  let baseOk: boolean
  if (item.entity) baseOk = entityAllowed(item, item.entity, can)
  //  Mục gom nhiều màn con: có quyền trên BẤT KỲ khóa nào là hiện, phần không
  //  được xem do chính trang tự ẩn. Xem `ModuleNavItem.entities`.
  else if (item.entities?.length || item.readEntities?.length) {
    baseOk =
      Boolean(item.entities?.some((khoa) => entityAllowed(item, khoa, can))) ||
      //  Khóa ĐỌC: quyền read, hoặc quyền quản lý khi mục khai `manage` (người quản lý mẫu HĐLĐ vẫn mở được). `action` của mục
      //  KHÔNG áp cho khóa đọc (N5 rà 24/12: stock.write không kèm stock.read từng làm hiện mục Mã chưa có đơn vị rồi gặp 403).
      Boolean(item.readEntities?.some((khoa) => can(khoa, 'read') || (item.manage && canManageEntity(khoa, can))))
  }
  //  Không khai khóa nào = luôn hiện (chủ ý — xem chú thích ở visibleNavItems).
  else baseOk = true
  //  Hiện thêm khi đọc được khóa phụ — nhưng vẫn phải ĐỌC được `entity` chính. Xem
  //  `ModuleNavItem.alsoReadable`.
  if (
    !baseOk &&
    item.entity &&
    can(item.entity, 'read') &&
    item.alsoReadable?.some((khoa) => can(khoa, 'read'))
  ) {
    baseOk = true
  }
  if (!baseOk) return false

  //  Gác KÉP cho báo cáo: xét SAU luật entity, NGƯỢC chiều mặc định của mục
  //  không khai `entity` (mặc định MỞ) — mục CÓ khai `reportKeys` mà bối cảnh
  //  thiếu/rỗng/không chứa khóa nào thì luôn ẨN (fail-closed, "chưa gán = đóng").
  if (item.reportKeys && !item.reportKeys.some((key) => ctx.reportKeys?.includes(key))) {
    return false
  }

  //  Lọc RUNTIME thêm: chỉ điều phối viên (approve) hoặc tài xế (isDriver) mới thấy.
  if (item.requireDispatchOrDriver) {
    const isDispatcher = item.entity ? can(item.entity, 'approve') : false
    return isDispatcher || Boolean(ctx.isDriver)
  }
  return true
}

/**
 * Màn ĐẦU TIÊN trong phân hệ mà người này xem được — để thay cho trang Tổng quan
 * khi họ không có quyền xem nó.
 *
 * Sinh ra 11/09/2026 (bao-CR-380): tài khoản chỉ có `warehouse.read` bấm vào
 * phân hệ Kho là rơi thẳng vào Tổng quan rồi ăn một ô đỏ, trong khi *Danh mục
 * Kho* ngay bên dưới họ xem được. Người dùng đọc ra "không có quyền vào Kho" và
 * dừng lại ở đó. Luật chung cho MỌI phân hệ: vào phân hệ thì đáp xuống việc mình
 * làm được, đừng đáp xuống cửa đóng.
 *
 * Bỏ qua ba loại mục: chính trang gốc (đó là trang vừa không vào được),
 * `crossModule` (dẫn sang phân hệ khác — đá người ta ra ngoài còn khó hiểu hơn)
 * và `hidden` (không vẽ trên menu, đẩy tới đó thì menu trái tối om).
 *
 * bao-CR-792 — mục chọn được là mục CHA có các mục con khác khóa nhau thì trả đường của mục con người này xem được
 * (`navItemLandingPath`), không trả cứng đường mục cha: người chỉ giữ khóa Lịch sử mua hàng vào Thu mua phải đáp xuống
 * Lịch sử mua hàng, không đáp xuống màn Tác động giá (đường của mục cha) rồi gặp trang cấm.
 */
export function firstAccessibleNavPath(
  module: ErpModule,
  can: CanFn,
  ctx: NavContext = {},
): string | null {
  const allItems = module.nav.flatMap((i) => (i.children?.length ? [i, ...i.children] : [i]))
  const item = allItems.find(
    (i) => i.path !== module.path && !i.crossModule && !isNavItemHidden(i, can) && itemAllowed(i, can, ctx),
  )
  return item ? navItemLandingPath(item, can, ctx) : null
}

/**
 * Người dùng có được XEM màn ứng với `pathname` trong `module` không.
 *
 * Chốt chặn thật vẫn ở backend (`require`); đây chỉ để **gõ thẳng URL** một màn
 * không có quyền thì bị chặn tử tế (trang 403) thay vì mở ra rồi API trả lỗi —
 * vá NF-20. Cùng nguồn luật với menu: quyền của màn = quyền của mục thanh bên
 * khớp path DÀI NHẤT (để trang chi tiết `/x/y/5` ăn theo quyền của mục danh sách
 * `/x/y`). Mục khai path cụ thể hơn mà KHÔNG có `entity` thì đó là chủ ý mở công
 * khai — tôn trọng, cho xem. Không mục nào khớp cũng cho xem (backend vẫn gác).
 */
export function canAccessRoute(
  module: ErpModule,
  pathname: string,
  can: CanFn,
  ctx: NavContext = {},
): boolean {
  const allItems = module.nav.flatMap((i) => (i.children?.length ? [...i.children, i] : [i]))
  const item = allItems
    .filter((i) => pathname === i.path || pathname.startsWith(`${i.path}/`))
    .sort((a, b) => b.path.length - a.path.length)[0]
  return item ? itemAllowed(item, can, ctx) : true
}
