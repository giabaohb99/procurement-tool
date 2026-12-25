import { FilterField } from '../components/FilterBar'
import type { FilterFieldDefinition } from '../components/conditional-filter'
import type { CardSlot } from '../hooks/useTableColumns'
import { condDate, condSelect, condSource, condText, DEPT_SRC, EMP_SRC } from './conditional-filters'
import DepartmentMembers from '../components/DepartmentMembers'
import ProductImages from '../components/ProductImages'
import PurchaseHistoryTable from '../components/PurchaseHistoryTable'
import EmployeeAccountCard from '../components/employee-account-card'
import EmployeeAvatar from '../components/employee-avatar'
import EmployeeSignatureCard from '../components/employee-signature-card'
import WarehousePurchaseLines from '../components/warehouse-purchase-lines'
import { CONTRACT_TYPES, contractTypeLabel } from '../utils/contractTypes'
import {
  CONTRACT_EXPIRY_STATES, CONTRACT_PARTY_TYPES, CONTRACT_STATUSES,
  contractExpiryLabel, contractStatusLabel, partyTypeLabel,
} from '../utils/contractStatus'
import {
  EMPLOYEE_STATUSES, PO_DOCUMENT_STATUSES, SUPPLIER_LEGAL_TYPES,
  employeeStatusLabel, poDocumentStatusLabel, supplierLegalTypeLabel,
} from '../utils/statusLabels'
import { fmtDateStr, fmtDateTime } from '../utils/datetime'
import { fmtPrice, fmtVND } from '../utils/money'
import { initialsOf } from '../utils/name'
import { SOURCE_TYPE_OPTIONS, sourceTypeLabel } from '../utils/payable'
import { PACKAGING_CRUDS } from './packaging-cruds'

export type FieldDef = {
  key: string
  label: string
  type?: 'text' | 'number' | 'textarea' | 'select' | 'checkbox' | 'date' | 'select-multiple'
  options?: { value: string; label: string }[]
  readonlyOnEdit?: boolean
  source?: {
    url: string; value?: string; label?: string
    labelWithCode?: boolean    // nhãn "MÃ · Tên" (mặc định chỉ hiện `label`)
    freeTextFallback?: boolean // tải danh mục lỗi / thiếu quyền → ô gõ tay thay vì ô chọn rỗng
    noAutoSelect?: boolean     // không tự điền khi danh mục chỉ có 1 mục (ô tùy chọn)
  }
  onValueChange?: (val: any, form: any, setForm: (k: string, v: any) => void) => void
  colorMap?: Record<string, string>   // map giá trị option → màu chữ (vd trạng thái: true→xanh, false→đỏ)
  zeroAsBlank?: boolean   // ô số FK-sentinel: giá trị 0 hiện rỗng (để trống = 0), tránh hiện "0" mặc định
  default?: any           // giá trị mặc định khi TẠO MỚI (bản ghi mới)
  hint?: string           // dòng chú thích nhỏ dưới ô nhập (giải thích ý nghĩa field)
  group?: string          // tên nhóm — form chi tiết chèn tiêu đề nhóm trước field đầu tiên của nhóm.
                          // Không đặt group thì form giữ nguyên dạng phẳng như cũ.
  fullWidth?: boolean     // chiếm trọn 1 dòng của lưới 2 cột + textarea cao hơn (CSS .form-row.full).
                          // Dành cho ô mô tả dài (địa chỉ kho, ghi chú), nằm nửa cột thì quá chật.
}
// link?: trả URL → cell thành clickable, điều hướng tới URL đó (chặn click lan ra dòng)
export type Column = {
  key: string; label: string; render?: (row: any) => any; link?: (row: any) => string
  // bao-CR-705: cột phụ ẩn sẵn (tick trong menu Cột mới hiện); `hiddenForOlderLayouts` cho cột ẩn sẵn
  // thêm vào bảng đã dùng; `noSort` cho cột tên do máy chủ gắn thêm (không có cột DB để sắp xếp).
  defaultHidden?: boolean; hiddenForOlderLayouts?: boolean; noSort?: boolean
  // duoc-CR-784: chỗ đặt cột khi danh sách hiện dạng thẻ trên điện thoại (chỉ có tác dụng khi cấu hình bật `cards`)
  card?: CardSlot
}

// bao-CR-294 — cột "Ngày cập nhật" dùng chung cho mọi bảng danh sách. Bấm header để sắp xếp
// theo lần cập nhật gần nhất (lần bấm đầu ra DESC — xem handleSort của CrudList).
// bao-CR-705 — cột phụ của danh sách ĐMH, ẩn sẵn kể cả với người đã lưu ẩn/hiện cột từ trước.
const PO_HIDDEN_EXTRA_COLS: Column[] = ([
  { key: 'department', label: 'Phòng lập', render: (r: any) => r.department || '' },
  { key: 'company_name', label: 'Công ty nhận hóa đơn', noSort: true, render: (r: any) => r.company_name || '' },
  { key: 'nspt', label: 'NSPT', render: (r: any) => r.nspt || '' },
  { key: 'created_by_name', label: 'Người tạo', noSort: true, render: (r: any) => r.created_by_name || '' },
  { key: 'payment_terms', label: 'Hình thức thanh toán', render: (r: any) => r.payment_terms || '' },
  { key: 'currency', label: 'Tiền tệ', render: (r: any) => r.currency || '' },
  { key: 'exchange_rate', label: 'Tỷ giá', render: (r: any) => (r.exchange_rate ? fmtPrice(r.exchange_rate) : '') },
  { key: 'etd_date', label: 'Ngày ETD', render: (r: any) => r.etd_date || '' },
  { key: 'customs_decl_no', label: 'Số tờ khai HQ', render: (r: any) => r.customs_decl_no || '' },
] as Column[]).map((c) => ({ ...c, defaultHidden: true, hiddenForOlderLayouts: true }))

// bao-CR-821 — cột + hai ô lọc theo người duyệt cho YCBG · YCMH · ĐMH. *Duyệt của tôi* chỉ hiện với người có
// quyền duyệt chứng từ (`perm`). Hai ô loại trừ nhau; *Duyệt của tôi* còn loại trừ ô Trạng thái (`clears`).
const APPROVER_NAME_COL: Column = {
  key: 'approver_name', label: 'Trưởng phòng phê duyệt', noSort: true, render: (r: any) => r.approver_name || '',
}
const MY_APPROVAL_FILTER: FilterField = {
  key: 'my_approval', label: 'Duyệt của tôi', type: 'select', perm: 'approve',
  options: [{ value: 'pending', label: 'Chờ tôi duyệt' }, { value: 'approved', label: 'Tôi đã duyệt' }],
  clears: ['approver_employee_id', 'status'],
}
const APPROVER_FILTER: FilterField = {
  key: 'approver_employee_id', label: 'Trưởng phòng phê duyệt', source: EMP_SRC, clears: ['my_approval'],
}

const UPDATED_AT_COL: Column = {
  key: 'updated_at', label: 'Ngày cập nhật', render: (r) => fmtDateTime(r.updated_at) || '—',
}

export type CrudConfig = {
  slug: string
  entity: string
  title: string
  apiPath: string
  columns: Column[]
  fields: FieldDef[]
  filters: FilterField[]
  /** Bộ lọc ĐIỀU KIỆN (chứa / bằng / lớn hơn / trong khoảng… + VÀ/HOẶC) — không khai báo thì
   *  màn hình chỉ có thanh lọc cơ bản. `name` PHẢI nằm trong FILTERABLE của controller. */
  condFilters?: FilterFieldDefinition[]
  importExport?: boolean
  /** duoc-CR-628: ẩn nút "Import CSV" (backend đã trả 410) nhưng GIỮ "Export CSV". */
  importDisabled?: boolean
  /** CR-068 — hiện nút "Xuất Excel": gọi GET {apiPath}/export/xlsx với bộ lọc + dòng đã tick +
   *  danh sách cột đang hiện. Backend phải có route đó và cấp hành động `export`.
   *  Bật cờ này cũng bật luôn CỘT TICK CHỌN dòng trên bảng. */
  exportXlsx?: boolean
  /** Cho phép nút "Xóa đã chọn" (xóa hàng loạt qua `DELETE {apiPath}?ids=`). Mặc định TẮT:
   *  cột tick chọn của CR-068 chỉ để chọn phiếu cần xuất, không mở thêm đường xóa dữ liệu. */
  /** bao-CR-547: bật nút "Xóa đã chọn". Chỉ xóa phiếu đang Nháp (`status === 'draft'`); phiếu khác
   *  trạng thái trong lựa chọn được giữ nguyên. Backend cũng chặn cả lô nếu lọt phiếu không Nháp. */
  bulkDelete?: boolean
  rowStyle?: (row: any) => any   // tô màu dòng theo điều kiện (vd HĐ sắp hết hạn)
  /** duoc-CR-784: màn hẹp (≤ 820px) hiện danh sách dạng THẺ thay vì bảng cuộn ngang — chỉ cụm Giá bao bì bật; cột khai chỗ đặt ở `Column.card`. */
  cards?: boolean
  idDefaultHidden?: boolean      // ẩn cột ID (cột tự thêm đầu bảng) mặc định — vẫn bật lại được ở menu Cột (duoc-CR-784)
  txn?: boolean                  // chứng từ giao dịch (PYC/PO/khảo sát/YCTT): ai có 'read' là xem danh sách được
  cloneable?: boolean            // hiện nút "Nhân bản" mỗi dòng → POST {apiPath}/{id}/clone tạo phiếu nháp mới
  detailExtra?: (row: any) => any  // section tùy biến render dưới form ở trang chi tiết (chỉ khi đã có bản ghi)
  // Tab phụ ở trang chi tiết (chỉ khi đã có bản ghi). Tab "Thông tin" luôn tự có, không cần khai báo.
  // Dùng khi nội dung phụ đủ lớn để tách khỏi form (vd Lịch sử mua hàng của sản phẩm).
  detailTabs?: { key: string; label: string; render: (row: any) => any }[]
  detailHeader?: (row: any) => any // chèn vào ĐẦU thanh tiêu đề trang chi tiết (vd ảnh đại diện nhân sự)
  // Chip mô tả dưới tên ở thẻ đầu trang chi tiết (mã, chức vụ, trạng thái…)
  detailChips?: (row: any) => { icon?: string; text: string; cls?: string }[]
  detailTwoCols?: boolean          // trang chi tiết chia 2 cột: form trái, thẻ phụ + lịch sử phải
  /** Khóa `entity` của nhật ký thao tác khi KHÁC khóa quyền `entity` (vd Báo giá VTBB: quyền `packaging_price_list`, nhật ký `packaging_cost_quote`). */
  auditEntity?: string
  /** Nút riêng của màn đặt cạnh nút "Thêm" ở đầu danh sách (vd "Nhập từ Excel" của Định mức bao bì). */
  headerExtra?: () => any
}

const badge = (v: any, on = 'Đang dùng', off = 'Ngừng') =>
  <span className={'badge ' + (v ? 'ok' : 'err')}>{v ? on : off}</span>

const SUP_TYPE = [
  { value: 'goods', label: 'NCC bán hàng' },
  { value: 'transport', label: 'Đơn vị vận chuyển' },
]

// B-03: bộ mã dời sang `utils/statusLabels.ts`. Giữ tên cũ để phần dưới khỏi phải đổi.
const EMPLOYEE_STATUS = EMPLOYEE_STATUSES

// bao-CR-350 (nhánh `main`) thêm một bảng tra mã ngay tại đây vì bên đó chưa chạy B-03.
// Nhánh này KHÔNG cần: `employeeStatusLabel` nhập từ `utils/statusLabels.ts` ở đầu tệp đã
// là bản dùng chung, và `tab_employee.status` ở đây đã là mã tiếng Anh nên so thẳng với
// 'official' là đủ. Giữ lại bản chép thứ hai chỉ tạo hai nguồn sự thật cho một bộ mã.

const DEPT_ACTIVE = [{ value: 'true', label: 'Hoạt động' }, { value: 'false', label: 'Đã ẩn' }]

// bao-CR-470 — mã danh sách pháp lý, khớp RegulationList của backend (customs/constants.py).
const REGULATION_LISTS = [
  { value: '1', label: 'NĐ 24/2026 · Phụ lục I' },
  { value: '2', label: 'NĐ 24/2026 · Phụ lục II' },
  { value: '3', label: 'NĐ 24/2026 · Phụ lục III (kiểm soát đặc biệt)' },
  { value: '4', label: 'NĐ 24/2026 · Phụ lục IV (ngưỡng khối lượng)' },
  { value: '10', label: 'TT 75/2025 · Hoạt chất cấm' },
  { value: '11', label: 'TT 01/2026 · Phải công bố theo lô' },
]
const regulationListLabel = (v: any) => REGULATION_LISTS.find((o) => o.value === String(v))?.label || String(v ?? '')

// bao-CR-531: loại hình pháp nhân — khớp `CompanyType` ở backend/app/modules/company/constants.py.
const COMPANY_TYPE_OPTIONS = [
  { value: '1', label: 'Công ty' },
  { value: '2', label: 'Hộ kinh doanh' },
]

const ACTIVE_OPTIONS = [
  { value: 'true', label: 'Đang dùng / Hiện' },
  { value: 'false', label: 'Ngừng / Ẩn' },
]

export const PAYMENT_TERMS_OPTIONS = [
  { value: 'Công nợ 60 ngày', label: 'Công nợ 60 ngày' },
  { value: 'Thanh toán 100% khi nhận hàng', label: 'Thanh toán 100% khi nhận hàng' },
  { value: 'Công nợ 30 ngày', label: 'Công nợ 30 ngày' },
  { value: 'Thanh toán trước khi giao hàng', label: 'Thanh toán trước khi giao hàng' },
  { value: 'Thanh toán 7 ngày sau khi nhận hàng', label: 'Thanh toán 7 ngày sau khi nhận hàng' },
  { value: 'Công nợ 20 ngày', label: 'Công nợ 20 ngày' },
  { value: 'Công nợ 15 ngày', label: 'Công nợ 15 ngày' },
]

// B-02: `expiry` giờ là MÃ (`expired` | `expiring_soon` | `valid`), không phải chữ hiển thị.
export const contractExpiryBadge = (e: string) => {
  if (!e) return '—'
  const c = e === 'expired' ? { bg: '#fee2e2', fg: '#b91c1c' } : e === 'expiring_soon' ? { bg: '#fef3c7', fg: '#d97706' } : { bg: '#dcfce7', fg: '#15803d' }
  return <span className="badge" style={{ background: c.bg, color: c.fg }}>{contractExpiryLabel(e)}</span>
}
// Tô cả dòng HĐ sắp/hết hạn (cảnh báo trực quan)
export const contractRowStyle = (r: any) => r.expiry === 'expired' ? { background: '#fdecea' } : r.expiry === 'expiring_soon' ? { background: '#fff7ed' } : undefined

// bao-CR-363: MỖI MỐC MỘT MÀU. Trước CR này 8 mốc chỉ dùng 2 màu (xanh `ok` + hổ phách
// `warn`), nên trên màn danh sách "Đã điều phối" và "Đã mua hàng" hiện ra y hệt nhau, và
// "Chờ duyệt / Bị trả lại / Đang xử lý / Đang mua hàng" cũng vậy. Thứ tự màu đi theo đúng
// thứ tự vòng đời, hai mốc liền kề luôn khác tông (bốn lớp mới khai ở `index.css`):
//   xám → hổ phách → xanh dương → tím → hồng sen → xanh mòng → xanh lá → xanh lá ĐẶC.
// ⚠️ Đổi `cls` ở đây thì phải kiểm cả `SR_STATUS` / `poBadge` bên dưới có dùng cùng mốc không
// — mỗi bảng trạng thái là một bộ màu riêng, đừng để hai bảng nói cùng một mốc bằng hai màu.
export const PR_STATUS: Record<string, { label: string; cls: string }> = {
  draft: { label: 'Nháp', cls: 'gray' },
  submitted: { label: 'Chờ duyệt', cls: 'warn' },
  approved: { label: 'Đã duyệt', cls: 'info' },
  // CR-034: TP duyệt xong phiếu dừng ở 'Đã duyệt' (chưa có NSTM, chưa tạo được ĐMH);
  // thu mua bấm Điều phối mới sang 'Đã điều phối' — mốc bắt đầu làm việc thật.
  dispatched: { label: 'Đã điều phối', cls: 'violet' },
  rejected: { label: 'Bị trả lại', cls: 'back' },   // Trả về — sửa & gửi duyệt lại được
  // bao-CR-292 (ticket 22): "Đang xử lý" tách 3 mốc theo mã đơn MISA + độ phủ mã hàng
  processing: { label: 'Đang xử lý', cls: 'pink' },      // đã có ĐMH, chưa đơn nào nhập MISA
  purchasing: { label: 'Đang mua hàng', cls: 'teal' },   // có ĐMH nhập MISA, mới phủ một phần mã hàng
  purchased: { label: 'Đã mua hàng', cls: 'ok' },        // mọi mã hàng đều có ĐMH nhập MISA
  // Hai mốc dưới là của luồng KHẢO SÁT, backend không bao giờ đặt cho PYC (xem
  // `purchase_request/service.py` — chỉ 8 mốc trên + cancelled). Giữ lại cho phiếu cũ,
  // và giữ ĐÚNG màu như `SR_STATUS` để một mốc không mang hai màu ở hai màn.
  survey_done: { label: 'Đã khảo sát', cls: 'teal' },
  pr_created: { label: 'Đã tạo YCMH', cls: 'ok' },
  done: { label: 'Hoàn thành', cls: 'done' },
  completed: { label: 'Hoàn thành', cls: 'done' },
  cancelled: { label: 'Đã từ chối', cls: 'err' },   // Từ chối — khóa phiếu
}
export const prBadge = (st: string) => {
  const s = PR_STATUS[String(st || '').toLowerCase()] || { label: st, cls: 'gray' }
  return <span className={'badge ' + s.cls}>{s.label}</span>
}

// Yêu cầu khảo sát: 'rejected' = TRẢ ĐƠN (sửa lại được), 'cancelled' = TỪ CHỐI (khóa đơn)
// bao-CR-363: cùng bệnh với `PR_STATUS` — 'Đã duyệt' và 'Đã khảo sát' trước đây chung màu
// xanh, 'Chờ duyệt' / 'Bị trả lại' / 'Đang xử lý' / 'Đã tạo YCMH' chung màu hổ phách.
// Mốc nào trùng tên với PYC thì dùng ĐÚNG màu của PYC.
export const SR_STATUS: Record<string, { label: string; cls: string }> = {
  draft: { label: 'Nháp', cls: 'gray' },
  submitted: { label: 'Chờ duyệt', cls: 'warn' },
  approved: { label: 'Đã duyệt', cls: 'info' },
  rejected: { label: 'Bị trả lại', cls: 'back' },
  cancelled: { label: 'Đã từ chối', cls: 'err' },
  processing: { label: 'Đang xử lý', cls: 'pink' },
  survey_done: { label: 'Đã khảo sát', cls: 'teal' },
  pr_created: { label: 'Đã tạo YCMH', cls: 'ok' },
  done: { label: 'Hoàn thành', cls: 'done' },
}
export const srBadge = (st: string) => {
  const s = SR_STATUS[String(st || '').toLowerCase()] || { label: st, cls: 'gray' }
  return <span className={'badge ' + s.cls}>{s.label}</span>
}

// bao-CR-363: 'Đã duyệt' · 'Đã nhận đủ' · 'Hoàn thành' trước đây chung một màu xanh, mà
// ba mốc đó là ba việc khác nhau hẳn (mới ký · hàng đã về · đã đóng đơn). Nay:
// đã duyệt (xanh dương) → đang xử lý (hồng sen) → nhận một phần (xanh mòng) →
// nhận đủ (xanh lá) → hoàn thành (xanh lá ĐẶC).
export const PO_STATUS: Record<string, { label: string; cls: string }> = {
  draft: { label: 'Nháp', cls: 'gray' },
  submitted: { label: 'Chờ duyệt', cls: 'warn' },
  approved: { label: 'Đã duyệt', cls: 'info' },
  partial: { label: 'Đã nhận một phần', cls: 'teal' },
  received: { label: 'Đã nhận đủ', cls: 'ok' },
  completed: { label: 'Hoàn thành', cls: 'done' },
  rejected: { label: 'Bị trả lại', cls: 'back' },
  cancelled: { label: 'Đã từ chối', cls: 'err' },
  processing: { label: 'Đang xử lý', cls: 'pink' },
}
export const poBadge = (st: string) => {
  const s = PO_STATUS[String(st || '').toLowerCase()] || { label: st, cls: 'gray' }
  return <span className={'badge ' + s.cls}>{s.label}</span>
}

// Hồ sơ chứng từ (Task 10b) — trạng thái cập nhật tay. B-06: cột lưu MÃ, nhãn lấy ở
// `statusLabels.ts`; ở đây chỉ còn bảng màu.
const DOC_STATUS_BADGE: Record<string, string> = {
  none: 'err',
  partial: 'warn',
  full: 'ok',
}
export const docStatusBadge = (st: string) => {
  const v = String(st || 'none')
  return <span className={'badge ' + (DOC_STATUS_BADGE[v] || 'gray')}>{poDocumentStatusLabel(v)}</span>
}

export const cruds: Record<string, CrudConfig> = {
  companies: {
    slug: 'companies', entity: 'company', title: 'Công ty', apiPath: '/api/companies', importExport: true,
    // KHÔNG khai báo detailHeader: đã bỏ logo pháp nhân, thẻ danh tính chỉ còn tên + chip.
    // KHÔNG bật detailTwoCols: công ty không có thẻ phụ nào bên phải, để 2 cột sẽ
    // bóp hẹp form và chừa một khoảng trống lớn. Form full chiều ngang, lịch sử xuống dưới.
    detailChips: (row) => [
      ...(row.code ? [{ icon: 'ti-hash', text: row.code, cls: 'code' }] : []),
      ...(row.tax_code ? [{ icon: 'ti-receipt-tax', text: `MST ${row.tax_code}` }] : []),
      ...(row.legal_rep_name ? [{ icon: 'ti-user-shield', text: row.legal_rep_name }] : []),
      { icon: row.is_active ? 'ti-circle-check' : 'ti-circle-x', text: row.is_active ? 'Đang dùng' : 'Ngừng' },
    ],
    columns: [
      // Ô Tên có chữ cái đầu của MÃ công ty làm ảnh đại diện (không còn logo tải lên)
      { key: 'name', label: 'Tên', render: (r) => (
        <span style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 0 }}>
          <span className="avatar" style={{ flex: 'none' }}>{((r.code || r.name || '?')[0] || '?').toUpperCase()}</span>
          <span style={{ minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis' }}>{r.name}</span>
        </span>
      ) },
      { key: 'code', label: 'Mã' }, { key: 'tax_code', label: 'MST' },
      { key: 'legal_rep_name', label: 'Người đại diện' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active) },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'code', label: 'Mã' }, { key: 'name', label: 'Tên' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    condFilters: [
      condText('code', 'Mã'), condText('name', 'Tên'), condText('tax_code', 'MST'),
      condSelect('is_active', 'Trạng thái', ACTIVE_OPTIONS, ['eq']),
    ],
    fields: [
      { key: 'code', label: 'Mã', readonlyOnEdit: true, group: 'Định danh' },
      { key: 'name', label: 'Tên pháp nhân', group: 'Định danh' },
      { key: 'tax_code', label: 'MST', group: 'Định danh' },
      // bao-CR-531: mã SỐ theo `company/constants.py` (CompanyType). Hộ kinh doanh -> bản in
      // Phiếu đề xuất mua hàng chỉ còn hai ô ký "Chủ hộ" + "Người lập".
      { key: 'company_type', label: 'Loại hình', type: 'select', default: '1', group: 'Định danh',
        options: COMPANY_TYPE_OPTIONS,
        hint: 'Hộ kinh doanh: phiếu đề xuất mua hàng in hai ô ký "Chủ hộ" + "Người lập".' },
      { key: 'invoice_email', label: 'Email nhận hóa đơn', group: 'Hóa đơn & Liên hệ',
        hint: 'Nơi nhận hóa đơn điện tử của pháp nhân này.' },
      { key: 'address', label: 'Địa chỉ', type: 'textarea', group: 'Hóa đơn & Liên hệ' },
      { key: 'legal_representative_id', label: 'Người đại diện pháp lý', type: 'select', group: 'Đại diện pháp lý',
        source: { url: '/api/employees', value: 'id', label: 'full_name' } },
      { key: 'legal_rep_title', label: 'Chức danh', group: 'Đại diện pháp lý',
        hint: 'Chức danh in trên hợp đồng / chứng từ, vd "Giám đốc".' },
      { key: 'parent', label: 'Công ty mẹ (ID)', type: 'number', zeroAsBlank: true, group: 'Tổ chức',
        hint: 'Nhập ID pháp nhân cấp trên; để trống nếu đây là công ty gốc.' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS, group: 'Tổ chức' },
    ],
  },
  suppliers: {
    slug: 'suppliers', entity: 'supplier', title: 'Nhà cung cấp', apiPath: '/api/suppliers', importExport: true,
    columns: [
      { key: 'code', label: 'Mã' }, { key: 'name', label: 'Tên pháp lý' },
      // B-03: cột lưu mã, hiện nhãn. `legal_type_label` do API gửi kèm.
      { key: 'legal_type', label: 'Loại NCC', render: (r) => r.legal_type_label || supplierLegalTypeLabel(r.legal_type) },
      { key: 'tax_code', label: 'MST' },
      { key: 'supplier_type', label: 'Vai trò', render: (r) => (r.supplier_type === 'transport' ? 'Vận chuyển' : 'Bán hàng') },
      { key: 'payment_terms', label: 'Thanh toán' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active) },
      UPDATED_AT_COL,
    ],
    filters: [
      // 'legal_type' đã bỏ: backend KHÔNG xử lý param này ở đâu (không có trong FILTERABLE,
      // cũng không có nhánh riêng) nên ô lọc đó xưa nay không có tác dụng.
      { key: 'code', label: 'Mã / viết tắt' }, { key: 'name', label: 'Tên NCC' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    // legal_type không nằm trong FILTERABLE của supplier nên không đưa vào đây
    condFilters: [
      condText('code', 'Mã / viết tắt'), condText('name', 'Tên NCC'), condText('tax_code', 'MST'),
      condSelect('supplier_type', 'Vai trò', SUP_TYPE),
      condSelect('is_active', 'Trạng thái', ACTIVE_OPTIONS, ['eq']),
    ],
    fields: [
      { key: 'code', label: 'Mã / viết tắt', readonlyOnEdit: true }, { key: 'name', label: 'Tên pháp lý' },
      { key: 'tax_code', label: 'MST' }, { key: 'address', label: 'Địa chỉ', type: 'textarea' },
      { key: 'supplier_type', label: 'Loại', type: 'select', options: SUP_TYPE },
      { key: 'payment_terms', label: 'Hình thức thanh toán', type: 'select', options: PAYMENT_TERMS_OPTIONS },       // Ô này gửi thẳng TỈ LỆ lên API (khác trang chi tiết NCC — ở đó nhập theo % rồi chia 100).
      // BE chặn 0 ≤ vat < 1 (CR-058), nên nhãn phải nói rõ đơn vị kẻo người dùng gõ 8 rồi ăn 422.
      { key: 'vat', label: 'VAT — tỉ lệ, dưới 1 (0.08 = 8%)', type: 'number' },
      // bao-CR-321 — điều khoản in trên ĐMH theo NCC; 0 / trống = bản in dùng mặc định (15 · 07 · 24h)
      { key: 'inspection_days', label: 'Số ngày kiểm tra hàng (trống = 15)', type: 'number' },
      { key: 'return_days', label: 'Số ngày thu hồi / đổi trả (trống = 07)', type: 'number' },
      { key: 'invoice_deadline', label: 'Thời gian nhận hóa đơn (trống = Chậm nhất 24h kể từ khi nhận hàng)' },
      { key: 'is_active', label: 'Đang dùng', type: 'checkbox' },
    ],
  },
  products: {
    slug: 'products', entity: 'product', title: 'Sản phẩm / Hàng hóa', apiPath: '/api/products', importExport: true,
    detailExtra: (row) => <ProductImages productId={row.id} />,
    detailTabs: [
      { key: 'history', label: 'Lịch sử mua hàng', render: (row) => <PurchaseHistoryTable productCode={row.code} /> },
    ],
    columns: [
      { key: 'thumbnail', label: 'Ảnh', render: (r) => r.thumbnail_url
          ? <img src={r.thumbnail_url} alt="" style={{ width: 40, height: 40, objectFit: 'cover', borderRadius: 6 }} />
          : <span style={{ color: '#cbd5e1' }}><i className="ti ti-photo" /></span> },
      { key: 'code', label: 'Mã VTBB/NL' }, { key: 'name', label: 'Tên VTBB/NL' }, { key: 'item_group', label: 'Phân loại' },
      { key: 'unit', label: 'ĐVT' },
      { key: 'hh_code', label: 'Mã HH' }, { key: 'hh_name', label: 'Tên SP (HH)' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active) },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'code', label: 'Mã VTBB/NL' }, { key: 'name', label: 'Tên' },
      { key: 'item_group', label: 'Phân loại', source: { url: '/api/item-groups', value: 'name', label: 'name' } },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    condFilters: [
      condText('code', 'Mã VTBB/NL'), condText('name', 'Tên VTBB/NL'),
      condSource('item_group', 'Phân loại', { url: '/api/item-groups', value: 'name', label: 'name' }),
      condSource('unit', 'ĐVT', { url: '/api/units', value: 'name', label: 'name' }),
      condText('hh_code', 'Mã HH (sản phẩm)'), condText('hh_name', 'Tên SP (HH)'),
      condSelect('is_active', 'Trạng thái', ACTIVE_OPTIONS, ['eq']),
    ],
    fields: [
      { key: 'code', label: 'Mã VTBB/NL', readonlyOnEdit: true }, { key: 'name', label: 'Tên VTBB/NL' },
      { key: 'invoice_name', label: 'Tên trên hóa đơn' }, { key: 'legal_name', label: 'Tên pháp lý' },
      { key: 'item_group', label: 'Phân loại', type: 'select', source: { url: '/api/item-groups', value: 'name', label: 'name' } },
      { key: 'unit', label: 'ĐVT' },
      { key: 'hh_code', label: 'Mã HH (sản phẩm)' }, { key: 'hh_name', label: 'Tên Sản phẩm (HH)' },
      { key: 'specs', label: 'Thông số kỹ thuật', type: 'textarea',
        hint: 'Tự điền vào ô "Xuất xứ / TSKT / chất liệu" của dòng hàng khi chọn SP này trong Đơn mua hàng.' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS, colorMap: { 'true': '#16a34a', 'false': '#dc2626' } },
    ],
  },
  contracts: {
    slug: 'contracts', entity: 'contract', title: 'Hợp đồng', apiPath: '/api/contracts',
    rowStyle: contractRowStyle,
    columns: [
      { key: 'code', label: 'Mã HĐ' },
      { key: 'party_type', label: 'Đối tượng', render: (r) => r.party_type_label || partyTypeLabel(r.party_type) },
      { key: 'party_name', label: 'Tên đối tượng', render: (r) => r.party_name || r.party_code },
      { key: 'title', label: 'Trích yếu' },
      { key: 'contract_type', label: 'Loại', render: (r) => contractTypeLabel(r.contract_type) || '—' },
      { key: 'end_date', label: 'Đến ngày' },
      { key: 'signed', label: 'Đã ký', render: (r) => (r.signed ? '✓' : '—') },
      { key: 'expiry', label: 'Hết hạn', render: (r) => contractExpiryBadge(r.expiry) },
      { key: 'status', label: 'Trạng thái', render: (r) => r.status_label || contractStatusLabel(r.status) },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'code', label: 'Mã HĐ' },
      { key: 'party_name', label: 'Tên đối tượng' },
      { key: 'status', label: 'Trạng thái', type: 'select', options: CONTRACT_STATUSES },
      // 'expiry' và 'signed' KHÔNG đưa xuống bộ lọc điều kiện được: controller tính riêng
      // (expiry so end_date với hôm nay, signed là cột bool xử lý ngoài apply_filters).
      { key: 'expiry', label: 'Tình trạng hết hạn', type: 'select', options: CONTRACT_EXPIRY_STATES },
      { key: 'signed', label: 'Đã ký', type: 'select', options: [{ value: 'true', label: 'Đã ký' }, { value: 'false', label: 'Chưa ký' }] },
    ],
    // `expiry` / `signed` là cột tính toán, không lọc điều kiện được -> chỉ có ở thanh lọc cơ bản
    condFilters: [
      condText('code', 'Mã HĐ'), condText('title', 'Trích yếu'),
      condText('party_name', 'Tên đối tượng'), condText('party_code', 'Mã đối tượng'),
      condSelect('party_type', 'Đối tượng', CONTRACT_PARTY_TYPES),
      condSelect('contract_type', 'Loại HĐ', CONTRACT_TYPES),
      condSelect('status', 'Trạng thái', CONTRACT_STATUSES),
      condDate('end_date', 'Ngày hết hạn'),
    ],
    fields: [],  // chi tiết dùng trang riêng (ContractDetail) — có đính kèm file
  },
  employees: {
    slug: 'employees', entity: 'employee', apiPath: '/api/employees',
    title: 'Nhân sự', importExport: true, importDisabled: true,
    detailHeader: (row) => (
      <EmployeeAvatar employeeId={row.id} fullName={row.full_name} avatar={row.avatar} hasAccount={!!row.user_id} />
    ),
    detailTwoCols: true,
    detailChips: (row) => [
      ...(row.code ? [{ icon: 'ti-id-badge-2', text: row.code, cls: 'code' }] : []),
      ...(row.position ? [{ icon: 'ti-briefcase', text: row.position }] : []),
      ...(row.department_name ? [{ icon: 'ti-building', text: row.department_name }] : []),
      ...(row.status ? [{ icon: 'ti-user-check', text: row.status_label || employeeStatusLabel(row.status) }] : []),
    ],
    // bao-CR-398: thêm thẻ Chữ ký cá nhân để Nhân sự/admin đặt chữ ký THAY nhân viên (bản v2 có
    // sẵn ở tab Tài khoản, bản cũ thiếu). `user_id` chỉ có ở API chi tiết; form chưa tải xong thì
    // undefined → thẻ để backend tự chặn ca chưa có tài khoản.
    detailExtra: (row) => (
      <>
        <EmployeeAccountCard employeeId={row.id} email={row.email} />
        <EmployeeSignatureCard employeeId={row.id} signature={row.signature}
                               hasAccount={row.user_id === undefined ? undefined : row.user_id > 0} />
      </>
    ),
    columns: [
      // Ảnh đại diện đi kèm luôn trong ô Họ tên (không tách cột riêng).
      // Ảnh lấy từ tài khoản đăng nhập; chưa có ảnh thì hiện chữ cái đầu của tên.
      { key: 'full_name', label: 'Họ tên', render: (r) => (
        <span style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 0 }}>
          {r.avatar
            ? <img src={r.avatar} alt="" className="avatar" style={{ objectFit: 'cover', flex: 'none' }} />
            : <span className="avatar" style={{ flex: 'none' }}>{initialsOf(r.full_name)}</span>}
          <span style={{ minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis' }}>{r.full_name}</span>
        </span>
      ) },
      { key: 'code', label: 'Mã NV' },
      { key: 'email', label: 'Email' },
      { key: 'department_name', label: 'Phòng ban' },
      { key: 'position', label: 'Vị trí' },
      // B-03: so với MÃ, hiện NHÃN. So với chuỗi 'Chính thức' thì sau khi chuyển mã
      // không dòng nào còn màu xanh nữa mà chẳng có lỗi nào nổ ra.
      { key: 'status', label: 'Trạng thái', render: (r) => {
        const nhan = r.status_label || employeeStatusLabel(r.status)
        return badge(r.status === 'official', nhan, nhan)
      } },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'code', label: 'Mã NV' }, { key: 'full_name', label: 'Họ tên' },
      { key: 'status', label: 'Trạng thái', type: 'select', options: EMPLOYEE_STATUS },
    ],
    condFilters: [
      condText('code', 'Mã NV'), condText('full_name', 'Họ tên'), condText('email', 'Email'),
      condSource('department_id', 'Phòng ban', { url: '/api/departments', value: 'id', label: 'name' }),
      condText('position', 'Vị trí / Chức vụ'),
      condSelect('status', 'Trạng thái', EMPLOYEE_STATUS),
      condSelect('is_active', 'Đang dùng', ACTIVE_OPTIONS, ['eq']),
    ],
    fields: [
      { key: 'code', label: 'Mã NV', readonlyOnEdit: true, group: 'Định danh' },
      { key: 'full_name', label: 'Họ tên', group: 'Định danh' },
      { key: 'email', label: 'Email', group: 'Liên hệ',
        hint: 'Cũng là tên đăng nhập của tài khoản — đổi email sẽ KHÔNG tự đổi tài khoản đã cấp.' },
      { key: 'phone', label: 'Số điện thoại', group: 'Liên hệ' },
      { key: 'department_id', label: 'Phòng ban', type: 'select', group: 'Công việc', source: { url: '/api/departments', value: 'id', label: 'name' } },
      // CR-022: đây là CHỨC DANH để hiển thị/in phiếu, KHÔNG cấp quyền cho tài khoản đăng nhập.
      { key: 'position', label: 'Vị trí / Chức vụ', group: 'Công việc',
        hint: 'Chỉ là chức danh hiển thị trên phiếu — không phải phân quyền. Quyền thật của tài khoản đặt ở màn "Phân quyền tài khoản".' },
      { key: 'status', label: 'Trạng thái', type: 'select', default: 'official', group: 'Công việc', options: EMPLOYEE_STATUS },
    ],
  },
  roles: {
    slug: 'roles', entity: 'role', title: 'Phân quyền tài khoản', apiPath: '/api/roles',
    columns: [
      { key: 'code', label: 'Mã Vai trò' },
      { key: 'name', label: 'Tên Vai trò' },
      { key: 'description', label: 'Mô tả' }
    ],
    filters: [
      { key: 'code', label: 'Mã' },
      { key: 'name', label: 'Tên' }
    ],
    // Danh sách vai trò dùng trang riêng (pages/RolePermissions — ma trận phân quyền, có ô
    // "Tìm vai trò" sẵn) nên không gắn bộ lọc điều kiện; entry này chỉ phục vụ trang chi tiết.
    fields: [
      { key: 'code', label: 'Mã Vai trò', readonlyOnEdit: true },
      { key: 'name', label: 'Tên Vai trò' },
      { key: 'description', label: 'Mô tả', type: 'textarea' }
    ],
  },
  'purchase-requests': {
    slug: 'purchase-requests', entity: 'purchase_request', title: 'Yêu cầu mua hàng (PYC)', apiPath: '/api/purchase-requests', txn: true, cloneable: true, exportXlsx: true,
    rowStyle: (r: any) => r.has_cancelled_line ? { background: '#fdecea' } : undefined,   // có dòng "Hủy đơn" → tô đỏ
    columns: [
      { key: 'code', label: 'Mã PYC' },
      { key: 'created_at', label: 'Ngày tạo', render: (r) => fmtDateTime(r.created_at) || '—' },
      UPDATED_AT_COL,
      { key: 'requester', label: 'Người yêu cầu' },
      { key: 'department', label: 'Bộ phận' },
      APPROVER_NAME_COL,   // bao-CR-821
      { key: 'need_date', label: 'Ngày cần hàng', render: (r) => (r.need_date ? fmtDateStr(r.need_date) : '—') },
      { key: 'total', label: 'Tổng tiền', render: (r) => (r.total ? fmtVND(r.total) + ' đ' : '0 đ') },
      { key: 'is_urgent', label: 'Gấp', render: (r) => (r.is_urgent ? <span className="badge warn">Gấp</span> : '—') },
      { key: 'status', label: 'Trạng thái', render: (r) => prBadge(r.status) },
    ],
    filters: [
      // Chỉ giữ ô tìm nhanh + các bộ lọc KHÔNG đưa xuống bộ lọc điều kiện được
      // (company_id / assignee / item_group / product lọc qua bảng con, không nằm trong FILTERABLE).
      { key: 'code', label: 'Mã PYC' },
      // CR-069: gõ một phần mã hoặc tên hàng đều ra (tìm trong các dòng hàng của phiếu)
      { key: 'product', label: 'Mã / tên hàng' },
      { key: 'company_id', label: 'Công ty', source: { url: '/api/companies', value: 'id', label: 'name' } },
      { key: 'assignee', label: 'NSTM phụ trách', source: { url: '/api/employees', value: 'code', label: 'full_name' } },
      { key: 'item_group', label: 'Phân loại', source: { url: '/api/item-groups', value: 'name', label: 'name' } },
      MY_APPROVAL_FILTER, APPROVER_FILTER,   // bao-CR-821
      { key: 'status', label: 'Trạng thái', type: 'select', clears: ['my_approval'], options: [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'dispatched', label: 'Đã điều phối' },
        { value: 'rejected', label: 'Bị trả lại' },
        { value: 'cancelled', label: 'Đã từ chối' },
        { value: 'processing', label: 'Đang xử lý' }, { value: 'purchasing', label: 'Đang mua hàng' },
        { value: 'purchased', label: 'Đã mua hàng' }, { value: 'completed', label: 'Hoàn thành' },
      ] },
    ],
    // company_id / assignee / item_group lọc qua bảng con hoặc scope -> không có trong FILTERABLE
    condFilters: [
      condText('code', 'Mã PYC'),
      // CR-088: hai ô này lọc theo ID (xem `conditional-filters.ts`).
      condSource('requester_id', 'Người yêu cầu', EMP_SRC),
      condSource('department_id', 'Bộ phận YC', DEPT_SRC),
      // bao-CR-316: hai mốc ngày RIÊNG — `request_date` là ngày LẬP phiếu, `received_date` là
      // ngày thu mua TIẾP NHẬN (rỗng = chưa tiếp nhận). Trước CR này chỉ có một ô, lọc ra lẫn
      // lộn cả hai loại ngày.
      condDate('request_date', 'Ngày lập phiếu'), condDate('received_date', 'Ngày tiếp nhận'),
      condDate('need_date', 'Ngày cần hàng'),
      { name: 'is_urgent', label: 'Đơn gấp', type: 'boolean' },
      condSelect('status', 'Trạng thái', [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'dispatched', label: 'Đã điều phối' },
        { value: 'rejected', label: 'Bị trả lại' },
        { value: 'cancelled', label: 'Đã từ chối' },
        { value: 'processing', label: 'Đang xử lý' }, { value: 'purchasing', label: 'Đang mua hàng' },
        { value: 'purchased', label: 'Đã mua hàng' }, { value: 'completed', label: 'Hoàn thành' }]),
    ],
    fields: [],  // chi tiết dùng trang riêng (PurchaseRequestDetail)
  },
  'survey-requests': {
    slug: 'survey-requests', entity: 'survey_request', title: 'Yêu cầu báo giá', apiPath: '/api/survey-requests', txn: true, cloneable: true, exportXlsx: true,
    columns: [
      { key: 'code', label: 'Mã phiếu' },
      { key: 'purpose', label: 'Mục đích' },
      { key: 'requester', label: 'Người yêu cầu' },
      { key: 'department', label: 'Bộ phận' },
      APPROVER_NAME_COL,   // bao-CR-821
      { key: 'created_at', label: 'Ngày tạo', render: (r) => fmtDateTime(r.created_at) || '—' },
      UPDATED_AT_COL,
      { key: 'status', label: 'Trạng thái', render: (r) => srBadge(r.status) },
    ],
    filters: [
      // company_id / assignee / item_group / product lọc qua bảng con → không đưa xuống bộ lọc điều kiện được
      { key: 'code', label: 'Mã phiếu' },
      // CR-069: dòng YCBG chưa có mã hàng → tìm trong Thông số kỹ thuật / Yêu cầu khác
      // và mã/tên SP của phương án ĐÃ CHỐT
      { key: 'product', label: 'Sản phẩm cần báo giá' },
      { key: 'company_id', label: 'Công ty', source: { url: '/api/companies', value: 'id', label: 'name' } },
      { key: 'assignee', label: 'NSTM phụ trách', source: { url: '/api/employees', value: 'code', label: 'full_name' } },
      { key: 'item_group', label: 'Phân loại', source: { url: '/api/item-groups', value: 'name', label: 'name' } },
      MY_APPROVAL_FILTER, APPROVER_FILTER,   // bao-CR-821
      { key: 'status', label: 'Trạng thái', type: 'select', clears: ['my_approval'], options: [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'processing', label: 'Đang xử lý' },
        { value: 'survey_done', label: 'Đã khảo sát' }, { value: 'pr_created', label: 'Đã tạo YCMH' },
        { value: 'done', label: 'Hoàn thành' }, { value: 'rejected', label: 'Bị trả lại' },
        { value: 'cancelled', label: 'Đã từ chối' }] },
    ],
    condFilters: [
      condText('code', 'Mã phiếu'),
      condSource('requester_id', 'Người yêu cầu', EMP_SRC),      // CR-088: lọc theo ID
      condSource('department_id', 'Bộ phận', DEPT_SRC),
      condDate('request_date', 'Ngày tạo'),
      condSelect('status', 'Trạng thái', [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'processing', label: 'Đang xử lý' },
        { value: 'survey_done', label: 'Đã khảo sát' }, { value: 'pr_created', label: 'Đã tạo YCMH' },
        { value: 'done', label: 'Hoàn thành' }, { value: 'rejected', label: 'Bị trả lại' },
        { value: 'cancelled', label: 'Đã từ chối' }]),
    ],
    fields: [],
  },
  warehouses: {
    slug: 'warehouses', entity: 'warehouse', title: 'Kho', apiPath: '/api/warehouses', importExport: true,
    detailTabs: [
      { key: 'po-lines', label: 'Đơn hàng về kho', render: (row) => <WarehousePurchaseLines warehouseCode={row.code} /> },
    ],
    columns: [
      { key: 'code', label: 'Mã' }, { key: 'name', label: 'Tên kho' },
      { key: 'address', label: 'Địa chỉ', render: (r) => <div style={{ maxWidth: 300, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={r.address}>{r.address || '—'}</div> },
      { key: 'is_active', label: 'Trạng thái', render: (r) => <div style={{ textAlign: 'center', minWidth: 80 }}>{badge(r.is_active)}</div> },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'code', label: 'Mã' }, { key: 'name', label: 'Tên kho' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    condFilters: [
      condText('code', 'Mã'), condText('name', 'Tên kho'),
      condSelect('is_active', 'Trạng thái', ACTIVE_OPTIONS, ['eq']),
    ],
    // KHÔNG khai báo detailHeader: kho không có ảnh/logo (giống trang Phòng ban).
    // Địa chỉ KHÔNG làm chip: nhiều kho ghi địa chỉ dài 150+ ký tự, có cả xuống dòng
    // (trụ sở + nhà máy + người nhận) -> nhét vào chip sẽ vỡ thẻ danh tính.
    detailChips: (row) => [
      ...(row.code && row.code !== row.name ? [{ icon: 'ti-hash', text: row.code, cls: 'code' }] : []),
      { icon: row.is_active ? 'ti-circle-check' : 'ti-circle-x', text: row.is_active ? 'Đang dùng' : 'Ngừng / Ẩn' },
    ],
    fields: [
      { key: 'code', label: 'Mã', readonlyOnEdit: true, group: 'Định danh',
        hint: 'Mã kho dùng khi import/export và khi chọn kho nhập ở dòng hàng. Không sửa được sau khi tạo.' },
      { key: 'name', label: 'Tên kho', group: 'Định danh',
        hint: 'Tên đầy đủ, hiện trên đơn mua hàng và phiếu nhập.' },
      // Địa chỉ thường dài / nhiều dòng -> cho trọn chiều ngang
      { key: 'address', label: 'Địa chỉ', type: 'textarea', group: 'Vị trí', fullWidth: true,
        hint: 'Nơi giao hàng thực tế. Ghi thêm người nhận / số điện thoại nếu cần.' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS, group: 'Tổ chức',
        colorMap: { 'true': '#16a34a', 'false': '#dc2626' },
        hint: 'Ngừng dùng sẽ ẩn khỏi ô chọn kho; dữ liệu cũ vẫn giữ nguyên.' },
    ],
  },
  units: {
    slug: 'units', entity: 'unit', title: 'Đơn vị tính', apiPath: '/api/units', importExport: true,
    columns: [
      { key: 'code', label: 'Mã' }, { key: 'name', label: 'Tên ĐVT' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active) },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'code', label: 'Mã' }, { key: 'name', label: 'Tên' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    condFilters: [
      condText('code', 'Mã'), condText('name', 'Tên ĐVT'),
      condSelect('is_active', 'Trạng thái', ACTIVE_OPTIONS, ['eq']),
    ],
    // KHÔNG khai báo detailHeader: ĐVT không có ảnh/logo (giống trang Phòng ban).
    // Nhiều ĐVT có mã TRÙNG tên ("Hộp"/"Hộp") -> chip mã lặp lại tiêu đề, chỉ hiện khi khác nhau.
    detailChips: (row) => [
      ...(row.code && row.code !== row.name ? [{ icon: 'ti-hash', text: row.code, cls: 'code' }] : []),
      { icon: row.is_active ? 'ti-circle-check' : 'ti-circle-x', text: row.is_active ? 'Đang dùng' : 'Ngừng / Ẩn' },
    ],
    fields: [
      { key: 'code', label: 'Mã', readonlyOnEdit: true, group: 'Định danh',
        hint: 'Mã dùng khi import/export và khi tham chiếu ĐVT ở dòng hàng. Không sửa được sau khi tạo.' },
      { key: 'name', label: 'Tên ĐVT', group: 'Định danh',
        hint: 'Tên hiển thị trong ô chọn ĐVT (Cái, Thùng, Kg…).' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS, group: 'Tổ chức',
        colorMap: { 'true': '#16a34a', 'false': '#dc2626' },
        hint: 'Ngừng dùng sẽ ẩn khỏi ô chọn ĐVT; dữ liệu cũ vẫn giữ nguyên.' },
    ],
  },
  'item-groups': {
    slug: 'item-groups', entity: 'item_group', title: 'Phân loại VTBB/NL', apiPath: '/api/item-groups', importExport: true,
    columns: [
      { key: 'name', label: 'Phân loại' },
      { key: 'std_days', label: 'Ngày QĐ (sẵn hàng)' }, { key: 'std_days_unavail', label: 'Ngày QĐ (không sẵn)' },
      { key: 'apply_date', label: 'Ngày áp dụng' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active) },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'name', label: 'Phân loại' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    condFilters: [
      condText('code', 'Mã'), condText('name', 'Phân loại'),
      condSelect('is_active', 'Trạng thái', ACTIVE_OPTIONS, ['eq']),
    ],
    // KHÔNG khai báo detailHeader: phân loại không có ảnh/logo (giống trang Phòng ban).
    detailChips: (row) => [
      ...(row.code ? [{ icon: 'ti-hash', text: row.code, cls: 'code' }] : []),
      ...(row.std_days || row.std_days_unavail
        ? [{ icon: 'ti-clock', text: `Ngày QĐ: ${row.std_days || '—'} (sẵn hàng) · ${row.std_days_unavail || '—'} (không sẵn)` }]
        : []),
      ...(row.apply_date ? [{ icon: 'ti-calendar', text: `Áp dụng từ ${row.apply_date}` }] : []),
      { icon: row.is_active ? 'ti-circle-check' : 'ti-circle-x', text: row.is_active ? 'Đang dùng' : 'Ngừng / Ẩn' },
    ],
    fields: [
      { key: 'name', label: 'Phân loại', readonlyOnEdit: true, group: 'Định danh' },
      { key: 'std_days', label: 'Số ngày QĐ khi NCC CÓ sẵn hàng', group: 'Thời gian quy định',
        hint: 'Số ngày chuẩn từ lúc đặt tới lúc nhận, dùng để tính hạn giao và cảnh báo trễ.' },
      { key: 'std_days_unavail', label: 'Số ngày QĐ khi KHÔNG sẵn hàng', group: 'Thời gian quy định',
        hint: 'Áp dụng khi NCC phải sản xuất/nhập thêm mới có hàng.' },
      { key: 'apply_date', label: 'Ngày áp dụng', group: 'Thời gian quy định',
        hint: 'Mốc bắt đầu áp dụng số ngày quy định ở trên.' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS, group: 'Khác',
        colorMap: { 'true': '#16a34a', 'false': '#dc2626' },
        hint: 'Ngừng dùng sẽ ẩn khỏi ô chọn phân loại; dữ liệu cũ vẫn giữ nguyên.' },
      // Ghi chú dài -> cho trọn chiều ngang, nằm nửa cột thì gõ vài chữ đã xuống dòng
      { key: 'note', label: 'Ghi chú', type: 'textarea', group: 'Khác', fullWidth: true },
    ],
  },
  departments: {
    slug: 'departments', entity: 'department', apiPath: '/api/departments',
    title: 'Phòng Ban', importExport: true, importDisabled: true,
    // KHÔNG khai báo detailHeader: phòng ban không có ảnh/logo, thẻ danh tính chỉ
    // gồm tên + chip mô tả (khác trang Công ty có logo tải lên được).
    // KHÔNG bật detailTwoCols: bảng nhân sự thuộc phòng cần trọn chiều ngang,
    // để 2 cột sẽ bóp hẹp cả form lẫn bảng. Form full ngang, nhân sự + lịch sử xuống dưới.
    detailChips: (row) => [
      ...(row.code ? [{ icon: 'ti-hash', text: row.code, cls: 'code' }] : []),
      ...(row.manager_name ? [{ icon: 'ti-user-star', text: `Trưởng BP: ${row.manager_name}` }] : []),
      { icon: row.is_active ? 'ti-circle-check' : 'ti-circle-x', text: row.is_active ? 'Hoạt động' : 'Đã ẩn' },
    ],
    columns: [
      { key: 'name', label: 'Phòng ban' },
      { key: 'manager_name', label: 'Trưởng bộ phận' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active, 'Hoạt động', 'Đã ẩn') },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'q', label: 'Tìm kiếm' },   // tìm chung: tên phòng ban / trưởng bộ phận
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: DEPT_ACTIVE },
    ],
    // manager_name là cột join (trưởng bộ phận) -> tìm qua ô "Tìm kiếm" chung, không lọc điều kiện được
    condFilters: [
      condText('code', 'Mã phòng ban'), condText('name', 'Tên phòng ban'),
      condSelect('is_active', 'Trạng thái', DEPT_ACTIVE, ['eq']),
    ],
    fields: [
      { key: 'code', label: 'Mã Phòng ban', readonlyOnEdit: true, group: 'Định danh' },
      { key: 'name', label: 'Tên Phòng ban', group: 'Định danh' },
      { key: 'manager_id', label: 'Trưởng bộ phận', type: 'select', group: 'Phụ trách',
        source: { url: '/api/employees', value: 'id', label: 'full_name' },
        hint: 'Người duyệt/ký thay mặt phòng ban trong luồng mua hàng.' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: DEPT_ACTIVE, group: 'Tổ chức',
        hint: 'Ẩn phòng ban đã giải thể; dữ liệu cũ vẫn giữ nguyên.' },
    ],
    detailExtra: (row) => <DepartmentMembers departmentId={row.id} managerId={row.manager_id} />,
  },
  'category-assignees': {
    slug: 'category-assignees', entity: 'category_assignee', title: 'Phân công phụ trách (theo phân loại)', apiPath: '/api/category-assignees',
    columns: [
      { key: 'item_group_name', label: 'Phân loại' },
      { key: 'primary_name', label: 'NSTM chính' },
      { key: 'backup_name', label: 'NSTM dự phòng' },
    ],
    // Màn danh sách dùng trang riêng (pages/CategoryAssignees) — bộ lọc điều kiện khai báo ở
    // config/conditional-filters.ts (CATEGORY_ASSIGNEE_COND_FILTERS); ở đây chỉ dùng cho trang chi tiết.
    filters: [],
    fields: [
      { key: 'item_group_id', label: 'Phân loại VTBB', type: 'select', source: { url: '/api/item-groups', value: 'id', label: 'name' } },
      { key: 'primary_employee_id', label: 'NSTM chính', type: 'select', source: { url: '/api/employees', value: 'id', label: 'full_name' } },
      { key: 'backup_employee_id', label: 'NSTM dự phòng', type: 'select', source: { url: '/api/employees', value: 'id', label: 'full_name' } },
    ],
  },
  'purchase-orders': {
    slug: 'purchase-orders', entity: 'purchase_order', title: 'Đơn mua hàng (PO)', apiPath: '/api/purchase-orders', txn: true, cloneable: true, exportXlsx: true,
    columns: [
      // bao-CR-693: mã PO là link thật — chuột phải / Ctrl + bấm mở đơn ở tab mới
      { key: 'code', label: 'Mã PO', link: (r) => `/purchase-orders/${r.id}` },
      // bao-CR-319: chỉ đánh dấu đơn nhập khẩu. Đơn trong nước là số đông nên để trống
      // cho gọn mắt — cột đầy chữ "Trong nước" thì cái cần thấy lại chìm đi.
      { key: 'order_type', label: 'Loại đơn', render: (r) => (Number(r.order_type) === 2
        ? <span className="badge" style={{ background: '#e0e7ff', color: '#3730a3' }}>{r.order_type_label || 'Nhập khẩu'}</span>
        : '') },
      { key: 'misa_code', label: 'Mã MISA', render: (r) => r.misa_code || '' },
      { key: 'created_at', label: 'Ngày đặt', render: (r) => fmtDateTime(r.created_at) || '' },
      UPDATED_AT_COL,
      { key: 'note', label: 'Ghi chú', render: (r) => {
        const t = String(r.note || '').trim();
        return t
          ? <span title={t} style={{ display: 'inline-block', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', verticalAlign: 'middle' }}>{t}</span>
          : '';
      } },
      { key: 'supplier_code', label: 'Nhà cung cấp', render: (r) => r.supplier_code || r.supplier_name || '' },
      { key: 'pr_code', label: 'Mã PYC', link: (r) => (r.pr_id ? `/purchase-requests/${r.pr_id}` : '') },
      // bao-CR-705: hai cột HIỆN sẵn + cụm cột phụ ẨN sẵn (đồng bộ màn v2). Tên do máy chủ gắn cả trang.
      { key: 'handler_dept_name', label: 'Phòng xử lý', noSort: true, render: (r) => r.handler_dept_name || '' },
      { key: 'approver_name', label: 'Trưởng phòng phê duyệt', noSort: true, render: (r) => r.approver_name || '' },
      ...PO_HIDDEN_EXTRA_COLS,
      { key: 'amount', label: 'Tiền hàng', render: (r) => (r.amount ? fmtVND(r.amount) + ' đ' : '0 đ') },
      { key: 'is_urgent', label: 'Gấp', render: (r) => (r.is_urgent ? <span className="badge warn">Gấp</span> : '') },
      { key: 'document_status', label: 'Hồ sơ chứng từ', render: (r) => docStatusBadge(r.document_status) },
      { key: 'status', label: 'Trạng thái', render: (r) => poBadge(r.status) },
    ],
    filters: [
      // company_id / item_group / invoice_no lọc qua bảng con hoặc scope → không đưa xuống
      // bộ lọc điều kiện được. Phần còn lại (NSPT, mã PYC, ngày đặt, hồ sơ chứng từ,
      // đơn gấp) đã có trong "Bộ lọc điều kiện".
      { key: 'code', label: 'Mã PO' },
      // Ticket #24 (bao-CR-301): mã MISA kéo ra lọc nhanh — kế toán tra đơn theo mã MISA
      // hằng ngày, mở "Bộ lọc điều kiện" từng lần quá chậm.
      { key: 'misa_code', label: 'Mã MISA' },
      // Ticket #17 (bao-CR-278): NCC kéo ra lọc nhanh — người thiếu supplier.read chỉ thấy
      // dropdown rỗng (FilterBar nuốt lỗi tải nguồn), không ăn 403.
      { key: 'supplier_code', label: 'Nhà cung cấp', source: { url: '/api/suppliers', value: 'code', label: 'name' } },
      { key: 'company_id', label: 'Công ty', source: { url: '/api/companies', value: 'id', label: 'name' } },
      { key: 'item_group', label: 'Phân loại', source: { url: '/api/item-groups', value: 'name', label: 'name' } },
      { key: 'invoice_no', label: 'Số hóa đơn' },
      MY_APPROVAL_FILTER, APPROVER_FILTER,   // bao-CR-821
      { key: 'status', label: 'Trạng thái', type: 'select', clears: ['my_approval'], options: [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'partial', label: 'Đã nhận một phần' },
        { value: 'received', label: 'Đã nhận đủ' }, { value: 'completed', label: 'Hoàn thành' },
        { value: 'rejected', label: 'Bị trả lại' }, { value: 'cancelled', label: 'Đã từ chối' }] },
    ],
    // Chỉ khai báo cột có trong service.FILTERABLE của purchase_order — cột ngoài whitelist
    // (item_group, invoice_no… lọc qua bảng con) backend sẽ bỏ qua.
    condFilters: [
      condText('code', 'Mã PO'), condText('misa_code', 'Mã MISA'), condText('pr_code', 'Mã PYC'),
      condSource('supplier_code', 'Nhà cung cấp', { url: '/api/suppliers', value: 'code', label: 'name' }),
      condSource('nspt_id', 'NSPT phụ trách', EMP_SRC),      // CR-088: lọc theo ID
      condSource('department_id', 'Bộ phận', DEPT_SRC),
      condDate('order_date', 'Ngày đặt'),
      condSelect('order_type', 'Loại đơn', [
        { value: '1', label: 'Trong nước' }, { value: '2', label: 'Nhập khẩu' }]),
      { name: 'is_urgent', label: 'Đơn gấp', type: 'boolean' },
      condSelect('document_status', 'Hồ sơ chứng từ', PO_DOCUMENT_STATUSES),
      condSelect('status', 'Trạng thái', [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'partial', label: 'Đã nhận một phần' },
        { value: 'received', label: 'Đã nhận đủ' }, { value: 'completed', label: 'Hoàn thành' },
        { value: 'rejected', label: 'Bị trả lại' }, { value: 'cancelled', label: 'Đã từ chối' }]),
    ],
    fields: [],  // chi tiết dùng trang riêng (PurchaseOrderDetail)
  },
  'payment-requests': {
    slug: 'payment-requests', entity: 'payment_request', title: 'Yêu cầu thanh toán', apiPath: '/api/payment-requests', txn: true,
    // bao-CR-525 — nút "Xuất Excel": tệp THEO DÒNG CHI TIẾT (mỗi dòng PO / hóa đơn một hàng), xem payment_request/export.py.
    exportXlsx: true,
    columns: [
      { key: 'code', label: 'Mã phiếu' },
      { key: 'request_date', label: 'Ngày lập' },
      { key: 'created_by_name', label: 'Người yêu cầu' },
      { key: 'supplier_name', label: 'Nhà cung cấp', render: (r) => r.supplier_name || r.supplier_code },
      // Ticket #26 (bao-CR-302): phiếu gồm nhiều PO nên mã MISA hiển thị gộp "MS1, MS2"
      { key: 'misa_code', label: 'Mã MISA' },
      { key: 'source_type', label: 'Loại', render: (r) => sourceTypeLabel(r.source_type) },
      { key: 'payment_method', label: 'Hình thức TT', render: (r) => (r.payment_method === 'cash' ? 'Tiền mặt' : 'Chuyển khoản') },
      { key: 'total', label: 'Số tiền', render: (r) => (r.total ? fmtVND(r.total) + ' đ' : '0 đ') },
      { key: 'status', label: 'Trạng thái', render: (r) => (r.status === 'cancelled' ? <span className="badge err">Đã từ chối</span> : poBadge(r.status === 'paid' ? 'received' : r.status)) },
      UPDATED_AT_COL,
    ],
    filters: [
      // po_code / company_id lọc qua bảng con hoặc scope → không đưa xuống bộ lọc điều kiện được
      { key: 'code', label: 'Mã phiếu' },
      { key: 'po_code', label: 'Mã PO' },
      // Ticket #26 (đợt 2): lọc theo mã MISA — backend đi qua dòng phiếu + ĐMH
      { key: 'misa_code', label: 'Mã MISA' },
      { key: 'company_id', label: 'Công ty', source: { url: '/api/companies', value: 'id', label: 'name' } },
      { key: 'status', label: 'Trạng thái', type: 'select', options: [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'paid', label: 'Đã chi' },
        { value: 'cancelled', label: 'Đã từ chối' }] },
    ],
    // po_code / company_id lọc qua bảng con hoặc scope -> không có trong FILTERABLE
    condFilters: [
      condText('code', 'Mã phiếu'),
      condSource('supplier_code', 'Nhà cung cấp', { url: '/api/suppliers', value: 'code', label: 'name' }),
      condSelect('source_type', 'Loại', SOURCE_TYPE_OPTIONS),
      condSelect('payment_method', 'Hình thức thanh toán',
        [{ value: 'transfer', label: 'Chuyển khoản' }, { value: 'cash', label: 'Tiền mặt' }]),
      condDate('request_date', 'Ngày lập'),
      condSelect('status', 'Trạng thái', [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'paid', label: 'Đã chi' },
        { value: 'cancelled', label: 'Đã từ chối' }]),
    ],
    fields: [],
  },
  'surveys': {
    slug: 'surveys', entity: 'survey', title: 'Khảo sát (NCC + Sản phẩm)', apiPath: '/api/surveys', txn: true, cloneable: true,
    columns: [
      { key: 'code', label: 'Mã phiếu' }, { key: 'sr_code', label: 'Mã YCBG' },
      { key: 'main_content', label: 'Nội dung chính' },
      { key: 'item_code', label: 'Mã hàng' },
      { key: 'item_group', label: 'Nhóm hàng' }, { key: 'nspt', label: 'NSPT' },
      { key: 'created_at', label: 'Ngày tạo', render: (r) => fmtDateTime(r.created_at) || '—' },
      UPDATED_AT_COL,
      { key: 'status', label: 'Trạng thái', render: (r) => srBadge(r.status) },
    ],
    filters: [
      // product_code nằm ở dòng khảo sát (bảng con) → không đưa xuống bộ lọc điều kiện được
      { key: 'code', label: 'Mã phiếu' },
      { key: 'product_code', label: 'Mã SP (NCC)' },
      { key: 'item_group', label: 'Nhóm hàng', source: { url: '/api/item-groups', value: 'name', label: 'name' } },
      { key: 'status', label: 'Trạng thái', type: 'select', options: [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'rejected', label: 'Bị trả lại' },
        { value: 'cancelled', label: 'Đã từ chối' }] },
    ],
    // product_code nằm ở dòng khảo sát (bảng con) -> không có trong FILTERABLE của survey
    condFilters: [
      condText('code', 'Mã phiếu'), condText('sr_code', 'Mã YCBG'), condText('pr_code', 'Mã PYC'),
      condText('main_content', 'Nội dung chính'), condText('item_code', 'Mã hàng'),
      condSource('item_group', 'Nhóm hàng', { url: '/api/item-groups', value: 'name', label: 'name' }),
      // Phiếu khảo sát CHƯA có cột `nspt_id` (CR-087 mới neo YCMH/YCBG/ĐMH) nên ô này vẫn
      // lọc theo TÊN. Đổi sang id ở đây là backend lặng lẽ bỏ qua điều kiện.
      condText('nspt', 'NSPT'),
      condSelect('status', 'Trạng thái', [
        { value: 'draft', label: 'Nháp' }, { value: 'submitted', label: 'Chờ duyệt' },
        { value: 'approved', label: 'Đã duyệt' }, { value: 'rejected', label: 'Bị trả lại' },
        { value: 'cancelled', label: 'Đã từ chối' }]),
    ],
    fields: [],
  },

  // bao-CR-453 GĐ3 — Danh mục Loại chi phí thu mua. Backend: /api/po-cost-types, entity purchase_cost_type.
  // `code` (SMALLINT): tự cấp, chỉ xem sau khi tạo.
  // `group_kind`: 1 Thuế nộp ngân sách · 2 Dịch vụ.
  // `creates_payable`: true = sinh công nợ ở Quyết toán (mặc định bật).
  'po-cost-types': {
    slug: 'po-cost-types', entity: 'purchase_cost_type', title: 'Loại chi phí thu mua',
    apiPath: '/api/po-cost-types',
    columns: [
      { key: 'code', label: 'Mã số', render: (r) => r.code ?? '—' },
      { key: 'name', label: 'Tên loại chi phí' },
      { key: 'group_kind', label: 'Nhóm', render: (r) => r.group_kind === 1 ? 'Thuế nộp ngân sách' : 'Dịch vụ' },
      { key: 'creates_payable', label: 'Sinh công nợ', render: (r) => badge(r.creates_payable, 'Có', 'Không') },
      { key: 'default_supplier_code', label: 'NCC mặc định', render: (r) => r.default_supplier_code || '—' },
      { key: 'default_vat', label: 'VAT % mặc định', render: (r) => r.default_vat != null ? `${r.default_vat}%` : '—' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active) },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'name', label: 'Tên' },
      { key: 'group_kind', label: 'Nhóm', type: 'select', options: [
        { value: '1', label: 'Thuế nộp ngân sách' }, { value: '2', label: 'Dịch vụ' }] },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    detailChips: (row) => [
      { icon: 'ti-hash', text: String(row.code ?? ''), cls: 'code' },
      { icon: row.is_active ? 'ti-circle-check' : 'ti-circle-x', text: row.is_active ? 'Đang dùng' : 'Ngừng dùng' },
    ],
    fields: [
      { key: 'code', label: 'Mã số', readonlyOnEdit: true, group: 'Định danh',
        hint: 'Tự cấp khi tạo, không đổi được. 15 mã seed sẵn (1–14, 99). Mã mới từ 15 trở lên.' },
      { key: 'name', label: 'Tên loại chi phí', group: 'Định danh' },
      { key: 'group_kind', label: 'Nhóm', type: 'select', group: 'Định danh',
        options: [{ value: '1', label: 'Thuế nộp ngân sách' }, { value: '2', label: 'Dịch vụ' }],
        hint: 'Nhóm Thuế: NCC mặc định thường là Ngân sách nhà nước (NSNN).' },
      { key: 'creates_payable', label: 'Sinh công nợ', type: 'checkbox', group: 'Quy tắc',
        default: true,
        hint: 'Bật = khi chốt Quyết toán hệ thống tự tạo khoản công nợ. Tắt cho khoản đã trả ngoài hệ thống.' },
      { key: 'default_supplier_code', label: 'NCC mặc định', group: 'Giá trị mặc định',
        hint: 'Tự điền khi chọn loại này trên bảng chi phí (không ghi đè ô đã điền).' },
      { key: 'default_allocation_method', label: 'Cách phân bổ mặc định', type: 'select',
        group: 'Giá trị mặc định',
        options: [
          { value: '1', label: 'Theo giá trị' }, { value: '2', label: 'Theo khối lượng' },
          { value: '3', label: 'Theo số lượng' }, { value: '4', label: 'Chỉ định một mã hàng' },
          { value: '5', label: 'Nhập tay' },
        ],
        default: '1',
      },
      { key: 'default_vat', label: 'VAT % mặc định', type: 'number', group: 'Giá trị mặc định',
        hint: 'Tự điền khi chọn loại (không ghi đè ô đã điền). 0 = không VAT mặc định.' },
      { key: 'sort_order', label: 'Thứ tự hiển thị', type: 'number', group: 'Tổ chức' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', group: 'Tổ chức',
        options: ACTIVE_OPTIONS, colorMap: { 'true': '#16a34a', 'false': '#dc2626' },
        hint: 'Ngừng dùng sẽ ẩn khỏi ô chọn loại chi phí; dòng đang dùng vẫn hiện tên kèm "(đã tắt)".' },
    ],
  },
  // bao-CR-470 — danh mục hóa chất theo văn bản, nguồn của thẻ "Pháp lý & thuế" màn Tra cứu giá
  // hải quan. Nạp sẵn bằng scripts/load_customs_catalogs.py; màn này để sửa / thêm khi văn bản đổi.
  // `list_code` là SỐ (RegulationList ở backend/app/modules/customs/constants.py).
  'customs-regulations': {
    slug: 'customs-regulations', entity: 'customs_regulation', title: 'Danh mục hóa chất theo văn bản',
    apiPath: '/api/customs-regulations', importExport: true,
    columns: [
      { key: 'list_code', label: 'Danh sách', render: (r) => regulationListLabel(r.list_code) },
      { key: 'seq_no', label: 'STT' },
      { key: 'name', label: 'Tên khoa học' }, { key: 'name_vi', label: 'Tên chất' },
      { key: 'cas_no', label: 'Số CAS' }, { key: 'formula', label: 'Công thức hóa học' },
      { key: 'category', label: 'Phân loại' },
      { key: 'threshold_kg', label: 'Ngưỡng (kg)', render: (r) => (r.threshold_kg == null ? '' : fmtVND(r.threshold_kg)) },
      { key: 'mixture_pct', label: 'Ngưỡng hỗn hợp (%)', render: (r) => (r.mixture_pct == null ? '' : `> ${r.mixture_pct}%`) },
      { key: 'banned_year', label: 'Năm cấm', render: (r) => r.banned_year || '' },
      { key: 'is_active', label: 'Trạng thái', render: (r) => badge(r.is_active) },
      UPDATED_AT_COL,
    ],
    filters: [
      { key: 'list_code', label: 'Danh sách', type: 'select', options: REGULATION_LISTS },
      { key: 'name', label: 'Tên' }, { key: 'cas_no', label: 'Số CAS' },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS },
    ],
    condFilters: [
      condSelect('list_code', 'Danh sách', REGULATION_LISTS, ['eq']),
      condText('seq_no', 'STT'), condText('name', 'Tên khoa học'), condText('name_vi', 'Tên chất'),
      condText('cas_no', 'Số CAS'), condText('formula', 'Công thức hóa học'),
      condText('category', 'Phân loại'),
      condSelect('is_active', 'Trạng thái', ACTIVE_OPTIONS, ['eq']),
    ],
    detailChips: (row) => [
      { icon: 'ti-book', text: regulationListLabel(row.list_code) },
      ...(row.cas_no ? [{ icon: 'ti-hash', text: `CAS ${row.cas_no}`, cls: 'code' }] : []),
      { icon: row.is_active ? 'ti-circle-check' : 'ti-circle-x', text: row.is_active ? 'Đang dùng' : 'Ngừng' },
    ],
    fields: [
      { key: 'list_code', label: 'Danh sách', type: 'select', options: REGULATION_LISTS, group: 'Định danh',
        hint: 'Văn bản và phụ lục chứa hóa chất này. Cảnh báo trên màn tra cứu chỉ lấy từ ba danh sách: hoạt chất cấm, NĐ 24 PL4 (có ngưỡng) và danh sách phải công bố.' },
      // duoc-CR-598 — STT trong phụ lục + công thức hóa học (khớp bản v2).
      { key: 'seq_no', label: 'STT trong phụ lục', group: 'Định danh',
        hint: 'Số thứ tự in trong văn bản (vd 59). Để trống nếu văn bản không đánh số.' },
      { key: 'name', label: 'Tên khoa học (danh pháp IUPAC)', group: 'Định danh', fullWidth: true },
      { key: 'name_vi', label: 'Tên chất', group: 'Định danh', fullWidth: true },
      { key: 'cas_no', label: 'Số CAS', group: 'Định danh',
        hint: 'Tra cứu theo công thức (H2SO4…) đổi ra số CAS rồi so đúng ô này.' },
      { key: 'formula', label: 'Công thức hóa học', group: 'Định danh' },
      { key: 'category', label: 'Phân loại', group: 'Định danh' },
      { key: 'threshold_kg', label: 'Ngưỡng khối lượng (kg)', type: 'number', group: 'Ràng buộc',
        hint: 'Chỉ NĐ 24/2026 Phụ lục IV có ngưỡng. Để trống nếu văn bản không nêu.' },
      { key: 'mixture_pct', label: 'Ngưỡng hàm lượng hỗn hợp (%)', type: 'number', group: 'Ràng buộc',
        hint: 'Hỗn hợp chứa chất này VƯỢT mức này (theo khối lượng) cũng thuộc danh mục. NĐ 24: Phụ lục II 5%; Phụ lục III nhóm 1 1%, nhóm 2 tiền chất công nghiệp 5%, còn lại 1%.' },
      { key: 'banned_year', label: 'Năm bắt đầu cấm', type: 'number', group: 'Ràng buộc', zeroAsBlank: true },
      { key: 'legal_basis', label: 'Căn cứ', group: 'Ràng buộc', fullWidth: true },
      { key: 'note', label: 'Ghi chú', type: 'textarea', group: 'Khác', fullWidth: true },
      { key: 'is_active', label: 'Trạng thái', type: 'select', options: ACTIVE_OPTIONS, group: 'Khác',
        colorMap: { 'true': '#16a34a', 'false': '#dc2626' },
        hint: 'Ngừng dùng thì không còn hiện trong tra cứu và cảnh báo.' },
    ],
  },
  // duoc-CR-784 — cụm Giá bao bì: Báo giá VTBB + Định mức bao bì (khai ở config/packaging-cruds.tsx)
  ...PACKAGING_CRUDS,
}
