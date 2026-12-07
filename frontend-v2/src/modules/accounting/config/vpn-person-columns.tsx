import { Badge } from '@/shared/ui/badge'
import type { DataTableColumn } from '@/shared/data-table'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnPersonAppSession, VpnPersonDevice, VpnPersonIp, VpnPersonSession } from '../types/vpn'
import { formatDuration } from '../utils/vpn-format'

/** Cột các bảng của trang chi tiết một nhân sự VPN (duoc-CR-805). Mã trạng thái 1 = đang nối / đang mở. */
const ACTIVE = 1

const statusBadge = (status: number, label: string) => (
  <Badge variant={status === ACTIVE ? 'default' : 'outline'}>{label}</Badge>
)

export const vpnSessionColumns: DataTableColumn<VpnPersonSession>[] = [
  { key: 'server', header: 'Máy chủ', width: 140, hideable: false, cell: (s) => <span className="font-medium">{s.server_name}</span> },
  { key: 'status', header: 'Trạng thái', width: 120, cell: (s) => statusBadge(s.status, s.status_label) },
  { key: 'connected_at', header: 'Bắt đầu', width: 160, cell: (s) => formatDateTime(s.connected_at) },
  { key: 'disconnected_at', header: 'Kết thúc', width: 160, cell: (s) => formatDateTime(s.disconnected_at) },
  { key: 'duration', header: 'Thời lượng', width: 120, align: 'right', cell: (s) => formatDuration(s.duration_seconds) },
  { key: 'client_ip', header: 'IP truy cập', width: 150, cell: (s) => s.client_ip },
  { key: 'virtual_ip', header: 'IP ảo', width: 140, defaultHidden: true, cell: (s) => s.client_virtual_ip },
  { key: 'device', header: 'Thiết bị', width: 240, cell: (s) => s.device_name },
]

export const vpnAppSessionColumns: DataTableColumn<VpnPersonAppSession>[] = [
  { key: 'logged_in_at', header: 'Đăng nhập lúc', width: 160, hideable: false, cell: (a) => formatDateTime(a.logged_in_at) },
  { key: 'logged_out_at', header: 'Thoát lúc', width: 160, cell: (a) => formatDateTime(a.logged_out_at) },
  { key: 'status', header: 'Trạng thái', width: 130, cell: (a) => statusBadge(a.status, a.status_label) },
  { key: 'reason', header: 'Lý do thoát', width: 140, cell: (a) => a.logout_reason_label },
  { key: 'device', header: 'Thiết bị', width: 240, cell: (a) => a.device_name },
  { key: 'client_ip', header: 'IP', width: 150, cell: (a) => a.client_ip },
]

export const vpnDeviceColumns: DataTableColumn<VpnPersonDevice>[] = [
  { key: 'device_name', header: 'Tên máy', width: 280, hideable: false, cell: (d) => <span className="font-medium">{d.device_name}</span> },
  { key: 'virtual_ip', header: 'IP ảo', width: 150, cell: (d) => d.virtual_ip },
  { key: 'registered_at', header: 'Ghi danh lúc', width: 160, cell: (d) => formatDateTime(d.registered_at) },
  { key: 'peer', header: 'Mã peer NetBird', width: 220, defaultHidden: true, cell: (d) => d.netbird_peer_id },
]

export const vpnIpColumns: DataTableColumn<VpnPersonIp>[] = [
  { key: 'ip', header: 'Địa chỉ IP', width: 170, hideable: false, cell: (i) => <span className="font-medium tabular-nums">{i.ip}</span> },
  { key: 'last_seen', header: 'Lần cuối', width: 160, cell: (i) => formatDateTime(i.last_seen) },
  { key: 'count', header: 'Số lần', width: 100, align: 'right', cell: (i) => i.count },
  { key: 'devices', header: 'Thiết bị đã dùng IP này', width: 320, wrap: true, cell: (i) => i.devices.join(', ') },
]
