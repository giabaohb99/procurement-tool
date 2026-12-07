import { apiGet } from '@/core/api'
import type { VpnAccessMatrix, VpnDevice, VpnPage, VpnPersonDetail, VpnServer, VpnSession } from '../types/vpn'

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

export function fetchVpnSessions(params: {
  page: number
  page_size: number
  status?: number
}): Promise<VpnPage<VpnSession>> {
  return apiGet<VpnPage<VpnSession>>('/api/vpn/sessions', { params })
}

export function fetchVpnPerson(remoteUserId: number): Promise<VpnPersonDetail> {
  return apiGet<VpnPersonDetail>(`/api/vpn/people/${remoteUserId}`)
}
