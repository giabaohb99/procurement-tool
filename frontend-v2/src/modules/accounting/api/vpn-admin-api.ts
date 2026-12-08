import { apiDelete, apiGet, apiPatch, apiPost, apiPut } from '@/core/api'
import type { VpnAccountCandidate, VpnBlockedIp, VpnOrgs, VpnPeerList, VpnServerCreateBody, VpnServerUpdateBody } from '../types/vpn'

/**
 * Đường GHI của phân hệ Kế toán — mỗi lệnh gửi ĐỒNG BỘ sang webvpn (hệ gốc) rồi mới trả lời. Lỗi chung: 409
 * `vpn_one_way` (đang một chiều), 502 `vpn_unavailable` (không gọi được webvpn), 422 `vpn_rejected` (câu
 * "Webvpn từ chối: …"), 404. Bản gương đổi theo vài giây sau qua webhook, nên hook gọi các hàm này nạp lại hai lượt.
 */

/** Ngắt một phiên kết nối đang mở. `sessionId` = id phiên BẢN GƯƠNG. Quyền `vpn_session.write`. */
export function killVpnSession(sessionId: number) {
  return apiPost<null>(`/api/vpn/sessions/${sessionId}/kill`)
}

/** IP đang bị chặn đăng nhập VPN. Quyền `vpn_session.read`. */
export function fetchVpnBlockedIps(): Promise<VpnBlockedIp[]> {
  return apiGet<VpnBlockedIp[]>('/api/vpn/blocked-ips')
}

/** Chặn một IP (ip ≤ 45 ký tự, lý do ≤ 255). Quyền `vpn_session.write`. */
export function blockVpnIp(body: { ip: string; reason: string }) {
  return apiPost<null>('/api/vpn/blocked-ips', body)
}

export function unblockVpnIp(blockId: number) {
  return apiDelete<null>(`/api/vpn/blocked-ips/${blockId}`)
}

/** Công ty / phòng ban bên webvpn cho ô chọn phạm vi máy chủ. Quyền `vpn_server.read`. */
export function fetchVpnOrgs(): Promise<VpnOrgs> {
  return apiGet<VpnOrgs>('/api/vpn/orgs')
}

/** Thêm máy chủ — quyền `vpn_server.create`. */
export function createVpnServer(body: VpnServerCreateBody) {
  return apiPost<null>('/api/vpn/servers', body)
}

/** Sửa máy chủ (kể cả Ngừng / Mở lại qua `status`) — quyền `vpn_server.write`. */
export function updateVpnServer(serverId: number, body: VpnServerUpdateBody) {
  return apiPatch<null>(`/api/vpn/servers/${serverId}`, body)
}

/** Xóa máy chủ — quyền `vpn_server.delete`. */
export function deleteVpnServer(serverId: number) {
  return apiDelete<null>(`/api/vpn/servers/${serverId}`)
}

/** Thêm tên miền bằng NHÃN (`misa`), webvpn tự ghép vùng DNS. Quyền `vpn_server.write`. */
export function addVpnServerDomain(serverId: number, label: string) {
  return apiPost<null>(`/api/vpn/servers/${serverId}/domains`, { label })
}

export function setVpnServerPrimaryDomain(serverId: number, domainId: number) {
  return apiPost<null>(`/api/vpn/servers/${serverId}/domains/${domainId}/primary`)
}

export function removeVpnServerDomain(serverId: number, domainId: number) {
  return apiDelete<null>(`/api/vpn/servers/${serverId}/domains/${domainId}`)
}

/** Thiết bị NetBird đọc sống từ webvpn (cả công ty). Quyền `vpn_device.read`; phạm vi của mình → 403. */
export function fetchVpnPeers(): Promise<VpnPeerList> {
  return apiGet<VpnPeerList>('/api/vpn/peers')
}

/** Đổi tên thiết bị NetBird (≤ 200 ký tự). Quyền `vpn_device.write`. */
export function renameVpnPeer(peerId: string, name: string) {
  return apiPut<null>(`/api/vpn/peers/${encodeURIComponent(peerId)}/name`, { name })
}

/** Xóa thiết bị khỏi NetBird — máy phải enroll lại. `name` chỉ để ghi nhật ký. Quyền `vpn_device.delete`. */
export function deleteVpnPeer(peerId: string, name: string) {
  return apiDelete<null>(`/api/vpn/peers/${encodeURIComponent(peerId)}`, { params: { name } })
}

/** Nhân sự ERP để chọn cấp tài khoản app VPN, kèm lý do chưa cấp được. Quyền `vpn_access.create`. */
export function fetchVpnAccountCandidates(): Promise<VpnAccountCandidate[]> {
  return apiGet<VpnAccountCandidate[]>('/api/vpn/accounts/candidates')
}

/**
 * Cấp tài khoản app VPN cho một nhân sự ERP: webvpn tạo người dùng vai trò Nhân viên, cấy quyền mặc định, gửi mail đặt
 * mật khẩu (mật khẩu ban đầu = mã NV). Thêm lỗi 422 `vpn_account_invalid` khi hồ sơ chưa đủ.
 */
export function createVpnAccount(employeeId: number) {
  return apiPost<null>('/api/vpn/accounts', { employee_id: employeeId })
}
