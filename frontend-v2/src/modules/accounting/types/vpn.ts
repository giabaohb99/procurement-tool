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
  kind: number
  kind_label: string
  name: string
  code: string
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
  domains: { name: string; is_primary: boolean }[]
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

export interface VpnSession {
  id: number
  status: number
  status_label: string
  server_name: string
  connected_at: string
  disconnected_at: string
  duration_seconds: number | null
  client_ip: string
  device_name: string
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

export interface VpnPage<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}
