/**
 * DANH SÁCH TÀI KHOẢN DEMO — chỉ dùng cho bản chạy DEV.
 *
 * ⚠️ Tệp này chứa mật khẩu. Nó **không được lọt vào bản build thật**, và chỗ chặn
 * duy nhất là: mọi nơi đọc `DEMO_ACCOUNTS` đều phải nằm sau `HIEN_MENU_DEV` của
 * `demo-account-switcher.tsx`. Hai hằng trong đó (`import.meta.env.DEV` và
 * `VITE_DEVELOPER_MODE`) đều được Vite thay bằng giá trị thật lúc build, nên khi
 * build KHÔNG khai `VITE_DEVELOPER_MODE` thì cả biểu thức gập thành `false` và
 * Rollup cắt sạch nhánh chết lẫn mô-đun này. Đã kiểm bằng cách `grep` mật khẩu
 * trong `dist/` sau khi build — thêm nơi dùng mới thì kiểm lại, đừng tin suông.
 *
 * Ngược lại: bản chạy trên máy chủ DEV CÓ khai biến đó, tức mật khẩu ở đây nằm
 * trong gói JS mà deverp phục vụ công khai. Chấp nhận được vì đúng bằng những gì
 * bản v1 (devthumua) đang làm và đây là tài khoản của CSDL dev; đừng đặt tài
 * khoản của hệ thật vào danh sách này.
 *
 * Đây là mật khẩu của CSDL seed dùng cho máy lập trình, không phải của hệ thật.
 */
export interface DemoAccount {
  /**
   * Thứ gõ vào ô đăng nhập: **mã nhân viên hoặc tên đăng nhập**, không bao giờ là
   * email — xem lý do ở khối chú thích của nhóm *TK Đặt xe* bên dưới. Đây cũng là
   * thứ dòng phụ trên menu hiện ra, nên nó phải là cái người xem gõ lại được.
   */
  username: string
  password: string
  /** Tên hiện trên menu — nói rõ VAI TRÒ vì đó là thứ người xem demo quan tâm. */
  label: string
  /** Xếp nhóm trong menu. */
  group: string
  /** Chú thích ngắn bên phải: pháp nhân hoặc phạm vi dữ liệu. */
  hint?: string
}

export const DEMO_ACCOUNTS: DemoAccount[] = [
  { username: 'DEGO0001', password: 'admin', label: 'Dego Admin', group: 'Quản trị', hint: 'toàn quyền' },
  { username: 'admin', password: 'admin', label: 'Quản trị viên (admin)', group: 'Quản trị', hint: 'toàn quyền' },

  // TK Đặt xe — 7 tài khoản test phân quyền phân hệ Đặt xe (mật khẩu: dego123).
  //  ⚠️ ĐĂNG NHẬP BẰNG MÃ NHÂN VIÊN, đừng đổi lại thành email (bao-CR-380, 11/09/2026).
  //  Bảy dòng này từng gõ email `@dego.com` mà bản seed dập lên hồ sơ, và danh sách seed
  //  ngày ấy lệch một mã: bấm "Hồ Ngọc Quế Anh" thì đăng nhập ra Nguyễn Minh Toàn, dấu tick
  //  đậu một nơi còn tên trên thanh tiêu đề một nẻo — khách bắt được trên dev. Mã nhân viên
  //  là khóa thật của hồ sơ: `authenticate` tra `Employee.code` rồi lấy tài khoản đang hoạt
  //  động của ĐÚNG người đó, không ai dập đè lên được, và `isCurrent` khớp thẳng `emp_code`.
  //  Vai trò lấy theo grant thật: `dept_head` → Trưởng bộ phận (NSU203, NSU171);
  //  `booking_dispatcher` → Điều phối viên (NSU056); `booking_driver` → Tài xế (NSU060,
  //  NSU058); còn lại là Nhân sự. Sửa dòng nào thì đối chiếu lại DB.
  { username: 'NSU204', password: 'dego123', label: 'Dương Hải Yến (NS1)', group: 'TK Đặt xe', hint: 'Nhân sự — chỉ xem của mình' },
  { username: 'NSU203', password: 'dego123', label: 'Nguyễn Đỗ Quyên (TP1)', group: 'TK Đặt xe', hint: 'Trưởng bộ phận — duyệt, xem phòng ban' },
  { username: 'NSU172', password: 'dego123', label: 'Hồ Ngọc Quế Anh (NS2)', group: 'TK Đặt xe', hint: 'Nhân sự — chỉ xem của mình' },
  { username: 'NSU171', password: 'dego123', label: 'Nguyễn Minh Toàn (TP2)', group: 'TK Đặt xe', hint: 'Trưởng bộ phận — duyệt, xem phòng ban' },
  { username: 'NSU056', password: 'dego123', label: 'Bùi Huỳnh Trường Thành (ĐPV)', group: 'TK Đặt xe', hint: 'Điều phối viên — điều phối xe/tài xế' },
  { username: 'NSU060', password: 'dego123', label: 'Lê Tấn Nhựt (TX1)', group: 'TK Đặt xe', hint: 'Tài xế — chỉ xem chuyến được giao' },
  { username: 'NSU058', password: 'dego123', label: 'Trần Quốc Thái (TX2)', group: 'TK Đặt xe', hint: 'Tài xế — chỉ xem chuyến được giao' },

  // Các tài khoản test chính có dữ liệu mẫu DB
  { username: 'TESTREQ', password: 'TESTREQ', label: 'TESTREQ', group: 'Tài khoản Test (Data)', hint: 'người tạo phiếu test' },
  { username: 'DEMONV', password: 'DEMONV', label: 'DEMONV', group: 'Tài khoản Test (Data)', hint: 'nhân viên' },
  { username: 'DEMOTP', password: 'DEMOTP', label: 'DEMOTP', group: 'Tài khoản Test (Data)', hint: 'trưởng phòng' },
  { username: 'DEMOQL', password: 'DEMOQL', label: 'DEMOQL', group: 'Tài khoản Test (Data)', hint: 'quản lý' },
  { username: 'DEMOAD', password: 'DEMOAD', label: 'DEMOAD', group: 'Tài khoản Test (Data)', hint: 'admin demo' },
  { username: 'DEMOTP2', password: 'DEMOTP2', label: 'DEMOTP2', group: 'Tài khoản Test (Data)', hint: 'trưởng phòng 2' },
  { username: 'DEMOTP3', password: 'DEMOTP3', label: 'DEMOTP3', group: 'Tài khoản Test (Data)', hint: 'trưởng phòng 3' },

  { username: 'DEMO_MANAGER', password: 'demo123', label: 'Trưởng bộ phận (DEMO_MANAGER)', group: 'Duyệt · Văn thư', hint: 'người duyệt bước 1' },
  { username: 'DEMO_STAFF', password: 'demo123', label: 'Nhân viên (DEMO_STAFF)', group: 'Duyệt · Văn thư', hint: 'người trình' },
  { username: 'TESTMEDEGO', password: 'TESTMEDEGO', label: 'Văn thư DEGO HOLDING', group: 'Duyệt · Văn thư', hint: 'pháp nhân mẹ' },
  { username: 'TESTCONAGRI', password: 'TESTCONAGRI', label: 'Văn thư AGRIPLANT', group: 'Duyệt · Văn thư', hint: 'pháp nhân con' },

  { username: 'DEMO_MANAGER_PURCHASE', password: 'demo123', label: 'Trưởng phòng Thu mua', group: 'Thu mua' },
  { username: 'DEMO_PURCHASER', password: 'demo123', label: 'Nhân viên Thu mua', group: 'Thu mua' },

  // Phòng ban tự mua hàng (bao-CR-414) — do `seed_tai_khoan_cr414.py` tạo, mật khẩu = mã.
  //  Bộ NHÀ MÁY ở phòng "Dego Organic": NM_MUA mang vai trò `pur_dept_manager` bậc `dept_proc`
  //  (chỉ thấy phiếu đã duyệt của phòng mình + phiếu được nhờ cho phòng mình).
  //  Bộ THU MUA ở phòng "Sản xuất -Thu mua": TM_FULL toàn quyền như cũ; TM_QL cùng vai trò
  //  quản lý nhưng có "Loại trừ phòng ban" = Dego Organic (không thấy nhà máy, trừ phiếu nhà
  //  máy nhờ mình); TM_AD là admin thu mua bậc `proc` + cùng ô loại trừ.
  //  MKT_YC / MKT_TP ở phòng "Hành chính" để đối chiếu phiếu phòng thường vẫn y như cũ.
  { username: 'NM_YC', password: 'NM_YC', label: 'Nhân sự nhà máy (NM_YC)', group: 'CR-414 · Nhà máy', hint: 'lập YCMH, chỉ xem của mình' },
  { username: 'NM_TP', password: 'NM_TP', label: 'Trưởng phòng nhà máy (NM_TP)', group: 'CR-414 · Nhà máy', hint: 'duyệt bước 1, xem phòng ban' },
  { username: 'NM_MUA', password: 'NM_MUA', label: 'Quản lý thu mua nhà máy (NM_MUA)', group: 'CR-414 · Nhà máy', hint: 'điều phối trong phòng mình' },
  { username: 'NM_NV', password: 'NM_NV', label: 'Nhân viên thu mua nhà máy (NM_NV)', group: 'CR-414 · Nhà máy', hint: 'chỉ phiếu được giao' },
  { username: 'TM_FULL', password: 'TM_FULL', label: 'Quản lý thu mua chung (TM_FULL)', group: 'CR-414 · Thu mua', hint: 'toàn quyền, không đổi' },
  { username: 'TM_QL', password: 'TM_QL', label: 'Quản lý thu mua trừ nhà máy (TM_QL)', group: 'CR-414 · Thu mua', hint: 'đủ quyền quản lý, loại trừ Dego Organic' },
  { username: 'TM_AD', password: 'TM_AD', label: 'Admin thu mua trừ nhà máy (TM_AD)', group: 'CR-414 · Thu mua', hint: 'chỉ đọc + điều phối, loại trừ Dego Organic' },
  { username: 'TM_NV', password: 'TM_NV', label: 'Nhân viên thu mua chung (TM_NV)', group: 'CR-414 · Thu mua', hint: 'chỉ phiếu được giao' },
  { username: 'MKT_YC', password: 'MKT_YC', label: 'Nhân sự phòng thường (MKT_YC)', group: 'CR-414 · Thu mua', hint: 'phòng Hành chính' },
  { username: 'MKT_TP', password: 'MKT_TP', label: 'Trưởng phòng thường (MKT_TP)', group: 'CR-414 · Thu mua', hint: 'phòng Hành chính' },

  // Kho (bao-CR-822) — do `seed_tai_khoan_kho.py` tạo, mật khẩu theo quy ước của nhóm CR-414.
  //  Mỗi tài khoản một vai mẫu của Kho. KHO_QL là "tài khoản thứ hai" của kịch bản demo: luật
  //  người xác nhận phải khác người lập. Viết thẳng từng dòng, không rút gọn bằng `.map()`.
  { username: 'KHO_TK', password: 'KHO_TK', label: 'Thủ kho (KHO_TK)', group: 'Kho', hint: 'lập và xác nhận ở kho mình, không xem giá' },
  { username: 'KHO_QL', password: 'KHO_QL', label: 'Quản lý kho (KHO_QL)', group: 'Kho', hint: 'xác nhận điều chỉnh, hủy phiếu, xem giá' },
  { username: 'KHO_KT', password: 'KHO_KT', label: 'Kế toán kho (KHO_KT)', group: 'Kho', hint: 'xem giá, báo cáo; không xác nhận' },

  // Văn thư ở TỪNG pháp nhân con — do `seed_van_thu_phap_nhan_con.py` tạo
  { username: 'VTAGRIPLANT', password: 'VTAGRIPLANT', label: 'Văn thư AGRIPLANT', group: 'Pháp nhân con' },
  { username: 'VTSAM', password: 'VTSAM', label: 'Văn thư SAM', group: 'Pháp nhân con' },
  { username: 'VTICARE', password: 'VTICARE', label: 'Văn thư Dược phẩm ICARE', group: 'Pháp nhân con' },
  { username: 'VTIDA', password: 'VTIDA', label: 'Văn thư XNK IDA Global', group: 'Pháp nhân con' },
  { username: 'VTABA', password: 'VTABA', label: 'Văn thư SX Hóa chất ABA', group: 'Pháp nhân con' },
  { username: 'VTNNABA', password: 'VTNNABA', label: 'Văn thư Hóa chất NN ABA', group: 'Pháp nhân con' },
  { username: 'VTNNDEGO', password: 'VTNNDEGO', label: 'Văn thư Hóa chất NN DEGO', group: 'Pháp nhân con' },
  { username: 'VTN2SBIO', password: 'VTN2SBIO', label: 'Văn thư N2SBIO Việt Nam', group: 'Pháp nhân con' },
  { username: 'VTBAMBOO', password: 'VTBAMBOO', label: 'Văn thư XNK SX TM Bamboo', group: 'Pháp nhân con' },
  { username: 'VTDRXANH', password: 'VTDRXANH', label: 'Văn thư NPP Dr Xanh', group: 'Pháp nhân con' },
  { username: 'VTHKDDRXANH', password: 'VTHKDDRXANH', label: 'Văn thư Hộ KD Dr Xanh', group: 'Pháp nhân con' },
  { username: 'VTDEGOHOLDING', password: 'VTDEGOHOLDING', label: 'Văn thư Dego Holding', group: 'Pháp nhân con' },

  { username: 'HDSD0001', password: 'helpadmin', label: 'Quản trị Hướng dẫn sử dụng', group: 'Khác' },
]
