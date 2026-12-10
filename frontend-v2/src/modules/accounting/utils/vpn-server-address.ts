import type { VpnServer } from '../types/vpn'

/**
 * Địa chỉ hiển thị của một máy chủ kế toán: tên miền chính nếu có (như webvpn), không có tên miền chính thì tên miền
 * đầu tiên, không có tên miền nào thì host:cổng (thiếu cổng thì chỉ host). Dùng chung cho bảng và thẻ màn hẹp.
 */
export function getVpnServerAddress(server: Pick<VpnServer, 'domains' | 'host' | 'port'>): string {
  const primary = server.domains.find((d) => d.is_primary) ?? server.domains[0]
  if (primary) return primary.name
  return server.port ? `${server.host}:${server.port}` : server.host
}
