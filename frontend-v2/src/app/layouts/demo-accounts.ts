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
  /**
   * Ẩn khỏi menu cho gọn, KHÔNG xóa: tài khoản vẫn còn trên dev và hiện lại bằng dòng *Hiện thêm tài khoản đã ẩn* ở cuối
   * menu. Chủ dự án chốt 28/12/2026: ẩn văn thư, nhà máy, pháp nhân con và phần Thu mua trùng vai.
   */
  hidden?: boolean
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
  { username: 'TESTMEDEGO', password: 'TESTMEDEGO', label: 'Văn thư DEGO HOLDING', group: 'Duyệt · Văn thư', hint: 'pháp nhân mẹ', hidden: true },
  { username: 'TESTCONAGRI', password: 'TESTCONAGRI', label: 'Văn thư AGRIPLANT', group: 'Duyệt · Văn thư', hint: 'pháp nhân con', hidden: true },

  { username: 'DEMO_MANAGER_PURCHASE', password: 'demo123', label: 'Trưởng phòng Thu mua', group: 'Thu mua' },
  { username: 'DEMO_PURCHASER', password: 'demo123', label: 'Nhân viên Thu mua', group: 'Thu mua' },

  // Phòng ban tự mua hàng (bao-CR-414) — do `seed_tai_khoan_cr414.py` tạo, mật khẩu = mã.
  //  Bộ NHÀ MÁY ở phòng "Dego Organic": NM_MUA mang vai trò `pur_dept_manager` bậc `dept_proc`
  //  (chỉ thấy phiếu đã duyệt của phòng mình + phiếu được nhờ cho phòng mình).
  //  Bộ THU MUA ở phòng "Sản xuất -Thu mua": TM_FULL toàn quyền như cũ; TM_QL cùng vai trò
  //  quản lý nhưng có "Loại trừ phòng ban" = Dego Organic (không thấy nhà máy, trừ phiếu nhà
  //  máy nhờ mình); TM_AD là admin thu mua bậc `proc` + cùng ô loại trừ.
  //  MKT_YC / MKT_TP ở phòng "Hành chính" để đối chiếu phiếu phòng thường vẫn y như cũ.
  { username: 'NM_YC', password: 'NM_YC', label: 'Nhân sự nhà máy (NM_YC)', group: 'CR-414 · Nhà máy', hint: 'lập YCMH, chỉ xem của mình', hidden: true },
  { username: 'NM_TP', password: 'NM_TP', label: 'Trưởng phòng nhà máy (NM_TP)', group: 'CR-414 · Nhà máy', hint: 'duyệt bước 1, xem phòng ban', hidden: true },
  { username: 'NM_MUA', password: 'NM_MUA', label: 'Quản lý thu mua nhà máy (NM_MUA)', group: 'CR-414 · Nhà máy', hint: 'điều phối trong phòng mình', hidden: true },
  { username: 'NM_NV', password: 'NM_NV', label: 'Nhân viên thu mua nhà máy (NM_NV)', group: 'CR-414 · Nhà máy', hint: 'chỉ phiếu được giao', hidden: true },
  { username: 'TM_FULL', password: 'TM_FULL', label: 'Quản lý thu mua chung (TM_FULL)', group: 'CR-414 · Thu mua', hint: 'toàn quyền, không đổi', hidden: true },
  { username: 'TM_QL', password: 'TM_QL', label: 'Quản lý thu mua trừ nhà máy (TM_QL)', group: 'CR-414 · Thu mua', hint: 'đủ quyền quản lý, loại trừ Dego Organic', hidden: true },
  { username: 'TM_AD', password: 'TM_AD', label: 'Admin thu mua trừ nhà máy (TM_AD)', group: 'CR-414 · Thu mua', hint: 'chỉ đọc + điều phối, loại trừ Dego Organic', hidden: true },
  { username: 'TM_NV', password: 'TM_NV', label: 'Nhân viên thu mua chung (TM_NV)', group: 'CR-414 · Thu mua', hint: 'chỉ phiếu được giao', hidden: true },
  { username: 'MKT_YC', password: 'MKT_YC', label: 'Nhân sự phòng thường (MKT_YC)', group: 'CR-414 · Thu mua', hint: 'phòng Hành chính' },
  { username: 'MKT_TP', password: 'MKT_TP', label: 'Trưởng phòng thường (MKT_TP)', group: 'CR-414 · Thu mua', hint: 'phòng Hành chính' },

  // Kho (bao-CR-822) — do `seed_tai_khoan_kho.py` tạo, mật khẩu theo quy ước của nhóm CR-414.
  //  Mỗi tài khoản một vai mẫu của Kho. KHO_QL là "tài khoản thứ hai" của kịch bản demo: luật
  //  người xác nhận phải khác người lập. Viết thẳng từng dòng, không rút gọn bằng `.map()`.
  { username: 'KHO_TK', password: 'KHO_TK', label: 'Thủ kho (KHO_TK)', group: 'Kho', hint: 'lập và xác nhận ở kho mình, không xem giá' },
  { username: 'KHO_QL', password: 'KHO_QL', label: 'Quản lý kho (KHO_QL)', group: 'Kho', hint: 'xác nhận điều chỉnh, hủy phiếu, xem giá' },
  { username: 'KHO_KT', password: 'KHO_KT', label: 'Kế toán kho (KHO_KT)', group: 'Kho', hint: 'xem giá, báo cáo; không xác nhận' },

  // Sản xuất: Yêu cầu và Đơn hàng sản xuất (plan 261225) — do `backend/app/seed_san_xuat_dev.py` tạo, mật khẩu chính là
  //  mã (chủ dự án chốt 26/12). Vai theo bảng ở phiếu kiểm mục 4; sửa dòng nào thì đối chiếu lại tệp seed. Viết thẳng
  //  từng dòng, không rút gọn bằng `.map()`.
  { username: 'SX_KD', password: 'SX_KD', label: 'Kinh doanh A (SX_KD)', group: 'Sản xuất', hint: 'lập yêu cầu, xem của mình; phòng KD A công ty 1' },
  { username: 'SX_KD3', password: 'SX_KD3', label: 'Kinh doanh A thứ hai (SX_KD3)', group: 'Sản xuất', hint: 'lập yêu cầu; cùng phòng KD A với SX_KD' },
  { username: 'SX_KD2', password: 'SX_KD2', label: 'Kinh doanh B (SX_KD2)', group: 'Sản xuất', hint: 'lập yêu cầu; phòng KD B công ty 1' },
  { username: 'SX_KDC', password: 'SX_KDC', label: 'Kinh doanh công ty 2 (SX_KDC)', group: 'Sản xuất', hint: 'lập yêu cầu; công ty thứ hai' },
  { username: 'SX_TPKD', password: 'SX_TPKD', label: 'Trưởng phòng Kinh doanh A (SX_TPKD)', group: 'Sản xuất', hint: 'duyệt yêu cầu phòng KD A' },
  { username: 'SX_TPKD2', password: 'SX_TPKD2', label: 'Trưởng phòng Kinh doanh B (SX_TPKD2)', group: 'Sản xuất', hint: 'duyệt yêu cầu phòng KD B' },
  { username: 'SX_CV', password: 'SX_CV', label: 'Chuyên viên Sản xuất (SX_CV)', group: 'Sản xuất', hint: 'lên đơn, sửa đơn, gửi duyệt, ghi nhập kho' },
  { username: 'SX_CV2', password: 'SX_CV2', label: 'Chuyên viên có đơn giá (SX_CV2)', group: 'Sản xuất', hint: 'như SX_CV, thêm xem và sửa đơn giá' },
  { username: 'SX_QL', password: 'SX_QL', label: 'Quản lý sản xuất (SX_QL)', group: 'Sản xuất', hint: 'như Chuyên viên, thêm hủy đơn, mở lại, hoàn lại' },
  { username: 'SX_CVC', password: 'SX_CVC', label: 'Chuyên viên Sản xuất công ty 2 (SX_CVC)', group: 'Sản xuất', hint: 'như SX_CV, phạm vi công ty thứ hai' },
  { username: 'SX_QLC', password: 'SX_QLC', label: 'Quản lý sản xuất công ty 2 (SX_QLC)', group: 'Sản xuất', hint: 'như SX_QL, phạm vi công ty thứ hai' },
  { username: 'SX_PL', password: 'SX_PL', label: 'Pháp lý (SX_PL)', group: 'Sản xuất', hint: 'bộ phận duyệt chặng 1' },
  { username: 'SX_NL', password: 'SX_NL', label: 'Nguyên liệu, BTP một (SX_NL)', group: 'Sản xuất', hint: 'bộ phận duyệt chặng 2' },
  { username: 'SX_NL2', password: 'SX_NL2', label: 'Nguyên liệu, BTP hai (SX_NL2)', group: 'Sản xuất', hint: 'bộ phận duyệt chặng 2, người thứ hai' },
  { username: 'SX_VT', password: 'SX_VT', label: 'Vật tư bao bì (SX_VT)', group: 'Sản xuất', hint: 'bộ phận duyệt chặng 2' },
  { username: 'SX_GV', password: 'SX_GV', label: 'Giá vốn (SX_GV)', group: 'Sản xuất', hint: 'bộ phận duyệt chặng 2' },
  { username: 'SX_SC', password: 'SX_SC', label: 'Sự cố (SX_SC)', group: 'Sản xuất', hint: 'bộ phận duyệt chặng 2, sửa số mẫu' },
  { username: 'SX_DL', password: 'SX_DL', label: 'QLDL (SX_DL)', group: 'Sản xuất', hint: 'bộ phận duyệt chặng 2' },
  { username: 'SX_NONE', password: 'SX_NONE', label: 'Không có quyền Sản xuất (SX_NONE)', group: 'Sản xuất', hint: 'thử chặn: không thấy menu Sản xuất' },

  // Văn thư ở TỪNG pháp nhân con — do `seed_van_thu_phap_nhan_con.py` tạo
  { username: 'VTAGRIPLANT', password: 'VTAGRIPLANT', label: 'Văn thư AGRIPLANT', group: 'Pháp nhân con', hidden: true },
  { username: 'VTSAM', password: 'VTSAM', label: 'Văn thư SAM', group: 'Pháp nhân con', hidden: true },
  { username: 'VTICARE', password: 'VTICARE', label: 'Văn thư Dược phẩm ICARE', group: 'Pháp nhân con', hidden: true },
  { username: 'VTIDA', password: 'VTIDA', label: 'Văn thư XNK IDA Global', group: 'Pháp nhân con', hidden: true },
  { username: 'VTABA', password: 'VTABA', label: 'Văn thư SX Hóa chất ABA', group: 'Pháp nhân con', hidden: true },
  { username: 'VTNNABA', password: 'VTNNABA', label: 'Văn thư Hóa chất NN ABA', group: 'Pháp nhân con', hidden: true },
  { username: 'VTNNDEGO', password: 'VTNNDEGO', label: 'Văn thư Hóa chất NN DEGO', group: 'Pháp nhân con', hidden: true },
  { username: 'VTN2SBIO', password: 'VTN2SBIO', label: 'Văn thư N2SBIO Việt Nam', group: 'Pháp nhân con', hidden: true },
  { username: 'VTBAMBOO', password: 'VTBAMBOO', label: 'Văn thư XNK SX TM Bamboo', group: 'Pháp nhân con', hidden: true },
  { username: 'VTDRXANH', password: 'VTDRXANH', label: 'Văn thư NPP Dr Xanh', group: 'Pháp nhân con', hidden: true },
  { username: 'VTHKDDRXANH', password: 'VTHKDDRXANH', label: 'Văn thư Hộ KD Dr Xanh', group: 'Pháp nhân con', hidden: true },
  { username: 'VTDEGOHOLDING', password: 'VTDEGOHOLDING', label: 'Văn thư Dego Holding', group: 'Pháp nhân con', hidden: true },

  { username: 'HDSD0001', password: 'helpadmin', label: 'Quản trị Hướng dẫn sử dụng', group: 'Khác' },
]
