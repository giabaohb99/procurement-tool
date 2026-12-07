import { Globe, Laptop } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnPersonDevice, VpnPersonIp } from '../types/vpn'

function Section({ icon: Icon, title, count, children }: {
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
          {count != null && <span className="text-sm font-normal text-muted-foreground">({count})</span>}
        </CardTitle>
      </CardHeader>
      <CardContent className="px-4 pt-1">{children}</CardContent>
    </Card>
  )
}

const Empty = ({ text }: { text: string }) => <p className="py-6 text-center text-sm text-muted-foreground">{text}</p>

interface VpnPersonNetworkCardsProps {
  devices: VpnPersonDevice[] | null | undefined
  ips: VpnPersonIp[] | null | undefined
}

/** Cột phải của trang chi tiết: thẻ Thiết bị + thẻ Địa chỉ IP (mỗi IP: lần cuối, số lần, thiết bị đã dùng). */
export function VpnPersonNetworkCards({ devices, ips }: VpnPersonNetworkCardsProps) {
  return (
    <div className="space-y-4">
      <Section icon={Laptop} title="Thiết bị" count={devices ? devices.length : null}>
        {devices === null ? (
          <Empty text="Bạn chưa được cấp quyền xem thiết bị." />
        ) : !devices?.length ? (
          <Empty text="Chưa ghi danh thiết bị nào." />
        ) : (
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
        )}
      </Section>
      <Section icon={Globe} title="Địa chỉ IP" count={ips ? ips.length : null}>
        {ips === null ? (
          <Empty text="Bạn chưa được cấp quyền xem phiên kết nối." />
        ) : !ips?.length ? (
          <Empty text="Chưa ghi nhận IP nào." />
        ) : (
          <ul>
            {ips.map((i) => (
              <li key={i.ip} className="border-b py-2.5 last:border-b-0">
                <div className="flex items-baseline justify-between gap-2">
                  <span className="text-sm font-medium tabular-nums">{i.ip}</span>
                  <span className="text-xs text-muted-foreground">{i.count} lần</span>
                </div>
                <div className="truncate text-xs text-muted-foreground">
                  Lần cuối {formatDateTime(i.last_seen)}
                  {i.devices.length > 0 && ` · ${i.devices.join(', ')}`}
                </div>
              </li>
            ))}
          </ul>
        )}
      </Section>
    </div>
  )
}
