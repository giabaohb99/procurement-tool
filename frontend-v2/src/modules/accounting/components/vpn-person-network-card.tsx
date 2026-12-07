import { Globe, Laptop } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { type ReactNode, useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { useVpnBlockedIps } from '../hooks/use-vpn-admin'
import type { VpnPersonDevice, VpnPersonIp } from '../types/vpn'
import { normalizeVpnIp } from '../utils/vpn-ip'
import { VpnBlockIpButton } from './vpn-block-ip-button'

function Section({
  icon: Icon,
  title,
  count,
  children,
}: {
  icon: LucideIcon
  title: string
  count: number | null
  children: ReactNode
}) {
  return (
    <Card className="gap-0 py-4">
      <CardHeader className="border-b px-4 [.border-b]:pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <Icon className="size-4 text-muted-foreground" aria-hidden />
          {title}
          {count != null && (
            <span className="text-sm font-normal text-muted-foreground">({count})</span>
          )}
        </CardTitle>
      </CardHeader>
      <CardContent className="px-4 pt-1">{children}</CardContent>
    </Card>
  )
}

const Empty = ({ text, compact }: { text: string; compact?: boolean }) => (
  <p className={cn('text-sm text-muted-foreground', compact ? 'py-2' : 'py-6 text-center')}>
    {text}
  </p>
)

interface VpnPersonListProps<T> {
  items: T[] | null | undefined
  /** Thẻ gộp của trang chi tiết: câu trống một dòng, canh trái. */
  compact?: boolean
}

/** Danh sách thiết bị của một người (`null` = thiếu quyền `vpn_device.read`). */
export function VpnPersonDeviceList({
  items: devices,
  compact,
}: VpnPersonListProps<VpnPersonDevice>) {
  if (devices === null)
    return <Empty compact={compact} text="Bạn chưa được cấp quyền xem thiết bị." />
  if (!devices?.length) return <Empty compact={compact} text="Chưa ghi danh thiết bị nào." />
  return (
    <ul>
      {devices.map((d) => (
        <li key={d.id} className="border-b py-2.5 last:border-b-0">
          <div className="truncate text-sm font-medium">{d.device_name}</div>
          <div className="text-xs text-muted-foreground">
            IP ảo {d.virtual_ip || '—'}
            {d.last_seen && ` · thấy lần cuối ${formatDateTime(d.last_seen)}`}
          </div>
        </li>
      ))}
    </ul>
  )
}

/**
 * Danh sách IP của một người (lần cuối, số lần, thiết bị đã dùng; `null` = thiếu quyền đọc phiên). Mỗi IP có nút Chặn
 * (người có `vpn_session.write`) hoặc nhãn "Đã chặn" — đối chiếu danh sách chặn, chỉ nạp khi cần.
 */
export function VpnPersonIpList({ items: ips, compact }: VpnPersonListProps<VpnPersonIp>) {
  const { can } = usePermission()
  //  Chỉ người được chặn / bỏ chặn mới cần biết IP nào đang bị chặn (nút Chặn chỉ hiện với họ) — nhân viên xem trang
  //  của chính mình thì không tải danh sách IP bị chặn của cả công ty.
  const { data: blockedRows } = useVpnBlockedIps(
    Array.isArray(ips) && ips.length > 0 && can('vpn_session', 'write'),
  )
  const blocked = useMemo(
    () => new Set((blockedRows ?? []).map((b) => normalizeVpnIp(b.ip))),
    [blockedRows],
  )
  if (ips === null)
    return <Empty compact={compact} text="Bạn chưa được cấp quyền xem phiên kết nối." />
  if (!ips?.length) return <Empty compact={compact} text="Chưa ghi nhận IP nào." />
  return (
    <ul>
      {ips.map((i) => (
        <li key={i.ip} className="border-b py-2.5 last:border-b-0">
          <div className="flex items-center justify-between gap-2">
            <span className="text-sm font-medium tabular-nums">{i.ip}</span>
            <span className="flex items-center gap-2">
              <span className="text-xs text-muted-foreground">{i.count} lần</span>
              <VpnBlockIpButton ip={i.ip} blocked={blocked.has(normalizeVpnIp(i.ip))} />
            </span>
          </div>
          <div className="truncate text-xs text-muted-foreground">
            Lần cuối {formatDateTime(i.last_seen)}
            {i.devices.length > 0 && ` · ${i.devices.join(', ')}`}
          </div>
        </li>
      ))}
    </ul>
  )
}

interface VpnPersonNetworkCardsProps {
  devices: VpnPersonDevice[] | null | undefined
  ips: VpnPersonIp[] | null | undefined
}

/** Hai thẻ riêng Thiết bị + Địa chỉ IP (Tổng quan của nhân viên). */
export function VpnPersonNetworkCards({ devices, ips }: VpnPersonNetworkCardsProps) {
  return (
    <div className="space-y-4">
      <Section icon={Laptop} title="Thiết bị" count={devices ? devices.length : null}>
        <VpnPersonDeviceList items={devices} />
      </Section>
      <Section icon={Globe} title="Địa chỉ IP" count={ips ? ips.length : null}>
        <VpnPersonIpList items={ips} />
      </Section>
    </div>
  )
}
