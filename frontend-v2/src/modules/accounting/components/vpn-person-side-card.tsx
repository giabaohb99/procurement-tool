import { Globe, Laptop, Server } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { Card } from '@/shared/ui/card'
import type { VpnPersonDetail } from '../types/vpn'
import { VpnPersonAccessList } from './vpn-person-access-card'
import { VpnPersonLoginDeviceList } from './vpn-person-login-device-list'
import { VpnPersonDeviceList, VpnPersonIpList } from './vpn-person-network-card'

function Block({
  icon: Icon,
  title,
  count,
  children,
}: {
  icon: LucideIcon
  title: string
  count: ReactNode
  children: ReactNode
}) {
  return (
    <section className="space-y-2 px-4 py-3">
      <h3 className="flex items-center gap-2 text-sm font-semibold">
        <Icon className="size-4 text-muted-foreground" aria-hidden />
        {title}
        {count != null && <span className="font-normal text-muted-foreground">({count})</span>}
      </h3>
      {/*  Danh sách dài (nhiều máy chủ / thiết bị / IP) cuộn TRONG khúc, khoảng 6 dòng — không đẩy khúc dưới ra khỏi màn. */}
      <div className="max-h-80 overflow-y-auto">{children}</div>
    </section>
  )
}

/**
 * Cột phải của trang chi tiết nhân sự VPN: MỘT thẻ gộp ba khúc Máy chủ · Thiết bị · Địa chỉ IP (anh Được 07/12/2026:
 * "chỗ này gom lại được hong") thay cho ba thẻ rời. Thân danh sách dùng chung với các thẻ riêng ở Tổng quan nhân viên.
 * Khúc Thiết bị là các máy người này ĐÃ ĐĂNG NHẬP (08/12/2026); người xem thiếu quyền đọc phiên thì lùi về danh sách
 * thiết bị đã ghi danh như cũ.
 */
export function VpnPersonSideCard({ detail }: { detail: VpnPersonDetail | undefined }) {
  const devices = detail?.devices
  const loginDevices = detail?.login_devices
  const ips = detail?.ips
  const allowed = detail?.access.filter((a) => a.allowed).length ?? 0
  return (
    <Card className="gap-0 divide-y py-1">
      <Block
        icon={Server}
        title="Quyền truy cập máy chủ"
        count={detail ? `${allowed}/${detail.access.length} được phép` : null}
      >
        <VpnPersonAccessList detail={detail} />
      </Block>
      {loginDevices ? (
        <Block icon={Laptop} title="Thiết bị đã đăng nhập" count={loginDevices.length}>
          <VpnPersonLoginDeviceList items={loginDevices} />
        </Block>
      ) : (
        <Block icon={Laptop} title="Thiết bị" count={devices ? devices.length : null}>
          <VpnPersonDeviceList items={devices} compact />
        </Block>
      )}
      <Block icon={Globe} title="Địa chỉ IP" count={ips ? ips.length : null}>
        <VpnPersonIpList items={ips} compact />
      </Block>
    </Card>
  )
}
