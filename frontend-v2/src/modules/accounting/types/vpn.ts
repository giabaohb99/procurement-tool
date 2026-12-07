/** Kiểu dữ liệu bản gương VPN (webvpn → ERP), khớp `backend/app/modules/vpn/read_service.py` (duoc-CR-805). */

export interface VpnPerson {
  remote_user_id: number
  employee_id: number
  employee_code: string
  full_name: string
  email: string
  company_name: string
  department_name: string
  /** Đã khớp sang nhân sự ERP chưa. */
  matched: boolean
  remote_status: number
  remote_status_label: string
}

export interface VpnServerScope {
  /** Id công ty / phòng ban BẢN GƯƠNG — cùng bộ id với `GET /api/vpn/orgs`. */
  id: number
  /** Bộ mã `vpn_org_kind`: 1 công ty · 2 phòng ban. */
  kind: number
  kind_label: string
  name: string
  code: string
}

export interface VpnServerDomain {
  id: number
  name: string
  is_primary: boolean
}

export interface VpnServer {
  id: number
  remote_id: number | null
  name: string
  host: string
  port: number | null
  status: number
  status_label: string
  description: string
  has_peer: boolean
  domains: VpnServerDomain[]
  scopes: VpnServerScope[]
  allowed_count: number
  active_session_count: number
  sync_state: number
  synced_at: string
}

export interface VpnAccessCell {
  allowed: boolean
  sync_state: number
  granted_at: string
}

export interface VpnAccessRow extends VpnPerson {
  /** Khóa là id máy chủ (chuỗi). Không có khóa = chưa từng được cấp. */
  cells: Record<string, VpnAccessCell>
}

export interface VpnFilterOption {
  id: number
  name: string
}

export interface VpnAccessMatrix {
  servers: { id: number; name: string; port: number | null; status: number }[]
  /** Lựa chọn của ô lọc — chỉ pháp nhân / phòng ban có người trong phạm vi được xem. */
  filters: { companies: VpnFilterOption[]; departments: VpnFilterOption[] }
  items: VpnAccessRow[]
  total: number
  page: number
  page_size: number
}

export interface VpnDevice {
  id: number
  device_name: string
  virtual_ip: string
  netbird_peer_id: string
  last_seen: string
  person: VpnPerson | null
}

/** Chi tiết một nhân sự webvpn (`GET /api/vpn/people/{id}`). Phần `null` = người xem không có quyền đọc khóa đó. */
export interface VpnPersonSession {
  id: number
  server_name: string
  status: number
  status_label: string
  connected_at: string
  disconnected_at: string
  last_heartbeat_at: string
  duration_seconds: number | null
  client_ip: string
  client_virtual_ip: string
  device_name: string
}

export interface VpnPersonAppSession {
  id: number
  device_name: string
  client_ip: string
  status: number
  status_label: string
  /** Bộ mã `vpn_logout_reason`: 1 đăng xuất · 2 thoát app · 3 mất kết nối; null khi còn mở. */
  logout_reason: number | null
  logout_reason_label: string
  logged_in_at: string
  logged_out_at: string
  last_heartbeat_at: string
}

export interface VpnPersonDevice {
  id: number
  device_name: string
  virtual_ip: string
  netbird_peer_id: string
  last_seen: string
}

export interface VpnPersonIp {
  ip: string
  count: number
  last_seen: string
  devices: string[]
}

export interface VpnPersonDetail {
  person: VpnPerson
  remote_role: number
  remote_role_label: string
  access: { server_id: number; server_name: string; allowed: boolean; granted_at: string; sync_state: number }[]
  active_sessions: VpnPersonSession[] | null
  sessions: VpnPersonSession[] | null
  app_sessions: VpnPersonAppSession[] | null
  devices: VpnPersonDevice[] | null
  ips: VpnPersonIp[] | null
}

/** Một dòng màn Hoạt động (`GET /api/vpn/activity`) — đã gộp sẵn ở máy chủ, mới nhất trước. */
export interface VpnActivityEvent {
  key: string
  /** `connect` = phiên kết nối máy chủ · `login` / `logout` = mở / thoát app máy bàn. */
  kind: 'connect' | 'login' | 'logout'
  at: string
  /** Mã trạng thái của phiên tương ứng: `vpn_session_status` (connect) hoặc `vpn_app_session_status` (login / logout). */
  status: number
  /** Bộ mã `vpn_logout_reason`; 0 khi không phải dòng đăng xuất. */
  logout_reason: number
  logout_reason_label: string
  server_name: string
  duration_seconds: number | null
  client_ip: string
  device_name: string
  person: VpnPerson | null
}

export interface VpnActivityPage {
  items: VpnActivityEvent[]
  total: number
  page: number
  page_size: number
  /** Lựa chọn ô lọc — chỉ người / máy chủ có hoạt động trong phạm vi được xem. */
  filters: { people: VpnFilterOption[]; servers: VpnFilterOption[] }
}

/** Phiên đang nối ở khối "Đang kết nối" của trang Tổng quan. */
export interface VpnActiveSession {
  id: number
  server_name: string
  connected_at: string
  client_ip: string
  device_name: string
  person: VpnPerson | null
}

/**
 * Số liệu trang Tổng quan (`GET /api/vpn/overview`). Khối nào người xem KHÔNG có quyền đọc khóa tương ứng thì máy chủ
 * bỏ hẳn khóa — luôn đọc kèm `?.`, đừng hiểu thiếu khóa là số 0.
 */
export interface VpnOverview {
  servers?: { total: number; active: number }
  access?: { people: number; grants: number; pending: number; rejected: number }
  sync?: { enabled: boolean; two_way: boolean; last_received_at: string }
  devices?: { total: number }
  sessions?: { active_count: number; app_online: number; logins_today: number; active: VpnActiveSession[] }
}

export interface VpnPage<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/** IP đang bị chặn đăng nhập VPN (`GET /api/vpn/blocked-ips`, bản gương webvpn), mới nhất trước. */
export interface VpnBlockedIp {
  id: number
  ip: string
  reason: string
  blocked_at: string
}

export interface VpnOrgOption {
  id: number
  name: string
  code: string
}

/** Công ty / phòng ban bên webvpn cho ô chọn phạm vi máy chủ (`GET /api/vpn/orgs`). */
export interface VpnOrgs {
  companies: VpnOrgOption[]
  departments: VpnOrgOption[]
}

/** Thân `POST /api/vpn/servers`. Webvpn bắt buộc ít nhất một công ty; phòng ban trống = cả công ty dùng chung. */
export interface VpnServerCreateBody {
  name: string
  host: string
  port: number | null
  description: string
  company_ids: number[]
  department_ids: number[]
}

/** Thân `PATCH /api/vpn/servers/{id}` — chỉ trường gửi lên mới đổi; danh sách phạm vi gửi lên là THAY TOÀN BỘ. */
export type VpnServerUpdateBody = Partial<VpnServerCreateBody> & { status?: number }

/** Kết quả gửi sang webvpn của một lần gạt quyền (`PUT /api/vpn/access`). */
export interface VpnAccessPush {
  status: 'applied' | 'rejected' | 'failed' | 'skipped'
  /** Mã lỗi của webvpn khi `rejected` (vd `out_of_scope_grant`); rỗng ở các trường hợp khác. */
  code: string
  message: string
}
