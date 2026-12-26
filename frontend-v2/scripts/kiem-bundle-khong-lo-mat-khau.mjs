/**
 * CHẶN MẬT KHẨU DEMO LỌT VÀO BẢN BUILD THẬT.
 *
 * `DemoAccountSwitcher` (đổi tài khoản nhanh khi trình diễn) đọc một danh sách
 * CÓ MẬT KHẨU. Chỗ chặn duy nhất là `import.meta.env.DEV` — Vite thay nó bằng
 * `false` lúc build nên Rollup cắt sạch nhánh chết lẫn mô-đun `demo-accounts`.
 *
 * Đó là suy luận, không phải bằng chứng. Script này mở thẳng bản build ra đếm.
 * Chạy sau mỗi lần đụng vào bộ chuyển tài khoản:
 *
 *   docker compose exec -T erp npm run build && \
 *   docker compose exec -T erp npm run kiem:bundle
 */
import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'

const THU_MUC = join('dist', 'assets')

//  Mật khẩu và định danh chỉ có trong mã dành cho bản DEV. Thấy bất kỳ chuỗi nào
//  trong bản build nghĩa là nhánh chết KHÔNG bị cắt — dừng build lại ngay.
const CAM = [
  'demo123',
  'helpadmin',
  'TESTCONAGRI',
  'TESTMEDEGO',
  'DEMO_MANAGER',
  'DEMO_PURCHASER',
  'DEMO_ACCOUNTS',
  'Đổi tài khoản nhanh',
  //  MỌI tên đăng nhập của `demo-accounts.ts`: nhiều nhóm có mật khẩu chính là mã (CR-414, Kho, Văn thư) hoặc mật khẩu
  //  chung, và chính tên đăng nhập lọt ra cũng là dấu nhánh DEV không bị cắt. Viết thẳng từng dòng. Bài
  //  `src/app/layouts/demo-accounts-bundle-guard.test.ts` đỏ khi có tên mới chưa vào đây. Trừ `admin` (chữ thường gặp trong
  //  bản build, quét là báo nhầm), đã khai ở bài kiểm.
  //  Quản trị
  'DEGO0001',
  'HDSD0001',
  //  TK Đặt xe
  'NSU204',
  'NSU203',
  'NSU172',
  'NSU171',
  'NSU056',
  'NSU060',
  'NSU058',
  //  Tài khoản Test (Data)
  'TESTREQ',
  'DEMONV',
  'DEMOTP',
  'DEMOQL',
  'DEMOAD',
  'DEMOTP2',
  'DEMOTP3',
  //  Duyệt, Văn thư, Thu mua
  'DEMO_STAFF',
  'DEMO_MANAGER_PURCHASE',
  //  CR-414 (bao-CR-414): mật khẩu chính là mã
  'NM_YC',
  'NM_TP',
  'NM_MUA',
  'NM_NV',
  'TM_FULL',
  'TM_QL',
  'TM_AD',
  'TM_NV',
  'MKT_YC',
  'MKT_TP',
  //  12 văn thư pháp nhân con — mật khẩu CHÍNH LÀ mã này, nên liệt kê đủ cả 12
  //  chứ không lấy mẫu vài cái. Đã có lần rút gọn danh sách bằng `.map()` trong
  //  `demo-accounts.ts` và cả 12 lọt vào bản build; chỉ có đếm đủ mới bắt được.
  'VTAGRIPLANT',
  'VTSAM',
  'VTICARE',
  'VTIDA',
  'VTABA',
  'VTNNABA',
  'VTNNDEGO',
  'VTN2SBIO',
  'VTBAMBOO',
  'VTDRXANH',
  'VTHKDDRXANH',
  'VTDEGOHOLDING',
  //  Nhóm Kho (bao-CR-822): mật khẩu theo quy ước chính là mã, nên liệt kê đủ.
  'KHO_TK',
  'KHO_QL',
  'KHO_KT',
  //  Sản xuất (seed_san_xuat_dev.py): mật khẩu chính là mã, nên liệt kê đủ 19.
  'SX_KD',
  'SX_KD2',
  'SX_KD3',
  'SX_KDC',
  'SX_TPKD',
  'SX_TPKD2',
  'SX_CV',
  'SX_CV2',
  'SX_QL',
  'SX_CVC',
  'SX_QLC',
  'SX_PL',
  'SX_NL',
  'SX_NL2',
  'SX_VT',
  'SX_GV',
  'SX_SC',
  'SX_DL',
  'SX_NONE',
]

let js
try {
  js = readdirSync(THU_MUC).filter((f) => f.endsWith('.js'))
} catch {
  console.error(`Chưa có bản build ở ${THU_MUC}. Chạy \`npm run build\` trước.`)
  process.exit(2)
}

const noiDung = js.map((f) => readFileSync(join(THU_MUC, f), 'utf8')).join('')
console.log(`Đã đọc ${js.length} tệp js · ${noiDung.length.toLocaleString('vi-VN')} ký tự`)

const loLot = []
for (const chuoi of CAM) {
  const dem = noiDung.split(chuoi).length - 1
  console.log(`  ${chuoi.padEnd(22)} ${dem === 0 ? 'không có' : `LỌT ${dem} lần`}`)
  if (dem > 0) loLot.push(chuoi)
}

if (loLot.length) {
  console.error(`\nHỎNG: ${loLot.length} chuỗi của bản DEV lọt vào bản build thật.`)
  process.exit(1)
}
console.log('\nSẠCH — không chuỗi nào của bản DEV lọt vào bản build thật.')
