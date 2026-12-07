import { apiGet, apiPut } from '@/core/api'
import type {
  VpnAccessMatrix,
  VpnActivityPage,
  VpnDevice,
  VpnOverview,
  VpnPage,
  VpnPersonDetail,
  VpnServer,
} from '../types/vpn'

/** Đường ĐỌC bản gương VPN (duoc-CR-805). Sửa vẫn làm ở webvpn — chưa có đường ghi. */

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
}

export function fetchVpnAccessMatrix(params: VpnAccessMatrixParams): Promise<VpnAccessMatrix> {
  return apiGet<VpnAccessMatrix>('/api/vpn/access/matrix', { params })
}

export function fetchVpnDevices(params: { page: number; page_size: number }): Promise<VpnPage<VpnDevice>> {
  return apiGet<VpnPage<VpnDevice>>('/api/vpn/devices', { params })
}

export function fetchVpnPerson(remoteUserId: number): Promise<VpnPersonDetail> {
  return apiGet<VpnPersonDetail>(`/api/vpn/people/${remoteUserId}`)
}

export interface VpnAccessToggleResult {
  allowed: boolean
  sync_state: number
  granted_at: string
}

/** Bật / tắt quyền một máy chủ cho một người — ghi ERP, chờ gửi sang webvpn. */
export function putVpnAccess(body: { remote_user_id: number; server_id: number; allowed: boolean }) {
  return apiPut<VpnAccessToggleResult>('/api/vpn/access', body)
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
