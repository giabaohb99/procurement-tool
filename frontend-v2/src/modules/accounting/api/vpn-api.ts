import { apiGet, apiPut } from '@/core/api'
import type {
  VpnAccessBulkBody,
  VpnAccessBulkResult,
  VpnAccessMatrix,
  VpnAccessPush,
  VpnActivityPage,
  VpnOverview,
  VpnPersonDetail,
  VpnServer,
} from '../types/vpn'

/** Đường ĐỌC bản gương VPN (duoc-CR-805). Đường GHI (gửi lệnh sang webvpn) nằm ở `vpn-admin-api.ts`. */

export function fetchVpnServers(): Promise<VpnServer[]> {
  return apiGet<VpnServer[]>('/api/vpn/servers')
}

export interface VpnAccessMatrixParams {
  page: number
  page_size: number
  search?: string
  server_id?: number
  only_granted?: boolean
  company_id?: number
  department_id?: number
  /** Cần `server_id`: true = chỉ người đang kết nối tới máy đó, false = chỉ người không kết nối. */
  connected?: boolean
}

export function fetchVpnAccessMatrix(params: VpnAccessMatrixParams): Promise<VpnAccessMatrix> {
  return apiGet<VpnAccessMatrix>('/api/vpn/access/matrix', { params })
}

export function fetchVpnPerson(remoteUserId: number): Promise<VpnPersonDetail> {
  return apiGet<VpnPersonDetail>(`/api/vpn/people/${remoteUserId}`)
}

export interface VpnAccessToggleResult {
  allowed: boolean
  sync_state: number
  granted_at: string
  /** Kết quả gửi NGAY sang webvpn — `rejected` thì ô đã trả về giá trị cũ. */
  push: VpnAccessPush
}

export interface VpnAccessToggleBody {
  remote_user_id: number
  server_id: number
  allowed: boolean
  /** Cấp cho người NGOÀI phạm vi pháp nhân / phòng ban của máy chủ — cần thêm quyền `vpn_access.approve`. */
  allow_out_of_scope?: boolean
}

/** Bật / tắt quyền một máy chủ cho một người — ghi ERP rồi gửi ngay sang webvpn, đọc kết quả ở `push`. */
export function putVpnAccess(body: VpnAccessToggleBody) {
  return apiPut<VpnAccessToggleResult>('/api/vpn/access', body)
}

/** Cấp / thu quyền HÀNG LOẠT (ma trận Quyền kết nối) — mỗi ô đi đúng đường của một lần gạt. Quyền `vpn_access.write`. */
export function putVpnAccessBulk(body: VpnAccessBulkBody) {
  return apiPut<VpnAccessBulkResult>('/api/vpn/access/bulk', body)
}

/** Chế độ đồng bộ với webvpn: `two_way` = ERP được sửa quyền và gửi sang; tắt = một chiều, công tắc khóa. */
export function fetchVpnSyncMode() {
  return apiGet<{ enabled: boolean; two_way: boolean }>('/api/vpn/sync-mode')
}

export interface VpnActivityParams {
  page: number
  page_size: number
  remote_user_id?: number
  server_id?: number
  /** `yyyy-mm-dd`, ngày Việt Nam — máy chủ tự đổi sang UTC. */
  date_from?: string
  date_to?: string
}

/** Dòng thời gian Hoạt động của mọi người trong phạm vi được xem (quyền `vpn_session.read`). */
export function fetchVpnActivity(params: VpnActivityParams): Promise<VpnActivityPage> {
  return apiGet<VpnActivityPage>('/api/vpn/activity', { params })
}

/** Số liệu trang Tổng quan Kế toán — mỗi khối chỉ có khi người xem đọc được khóa của nó. */
export function fetchVpnOverview(): Promise<VpnOverview> {
  return apiGet<VpnOverview>('/api/vpn/overview')
}
