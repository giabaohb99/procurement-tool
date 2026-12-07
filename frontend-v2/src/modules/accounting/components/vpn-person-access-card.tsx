import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { Input } from '@/shared/ui/input'
import type { VpnPersonDetail } from '../types/vpn'
import { VPN_ACCESS_SEARCH_THRESHOLD, sortVpnPersonAccess } from '../utils/vpn-person-access-order'
import { VpnAccessSwitch } from './vpn-access-switch'

interface VpnPersonAccessCardProps {
  detail: VpnPersonDetail | undefined
  className?: string
  /** Bản "Máy chủ của tôi" ở Tổng quan của nhân viên: không có công tắc, chữ nói theo ngôi thứ nhất. */
  personal?: boolean
}

interface VpnPersonAccessListProps {
  detail: VpnPersonDetail | undefined
  personal?: boolean
}

/**
 * Danh sách máy chủ của một người — như webvpn: mỗi máy chủ một dòng có công tắc; thêm chấm xanh + IP khi người đó ĐANG
 * kết nối máy chủ đó. Gạt công tắc = ghi ERP + chờ gửi sang webvpn (dùng chung `VpnAccessSwitch` với ma trận). Dùng trong
 * thẻ riêng bên dưới và trong thẻ gộp của trang chi tiết nhân sự.
 */
export function VpnPersonAccessList({ detail, personal = false }: VpnPersonAccessListProps) {
  const active = useMemo(() => detail?.active_sessions ?? [], [detail?.active_sessions])
  const [search, setSearch] = useState('')
  const all = useMemo(() => detail?.access ?? [], [detail?.access])
  //  Nhiều máy chủ (anh Được: "nếu nhiều server thì hiện như nào"): đang kết nối → có quyền → không quyền; quá
  //  `VPN_ACCESS_SEARCH_THRESHOLD` dòng thì có ô tìm. Chiều cao do chỗ đặt danh sách quyết (thẻ gộp cho cuộn).
  const rows = useMemo(
    () => sortVpnPersonAccess(all, new Set(active.map((s) => s.server_name)), search),
    [all, active, search],
  )
  if (detail && all.length === 0) {
    return (
      <p className="py-2 text-sm text-muted-foreground">
        {personal ? 'Bạn chưa được cấp quyền vào máy chủ kế toán nào.' : 'Chưa có máy chủ nào.'}
      </p>
    )
  }
  return (
    <div className="space-y-2">
      {all.length > VPN_ACCESS_SEARCH_THRESHOLD && (
        <div className="relative">
          <Search
            className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground"
            aria-hidden
          />
          <Input
            className="h-8 pl-8"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Tìm máy chủ…"
            aria-label="Tìm máy chủ"
          />
        </div>
      )}
      {rows.length === 0 && (
        <p className="py-2 text-sm text-muted-foreground">Không có máy chủ nào khớp.</p>
      )}
      <div className="divide-y">
        {rows.map((a) => {
          const live = active.find((s) => s.server_name === a.server_name)
          return (
            <div
              key={a.server_id}
              className="flex items-center justify-between gap-3 py-2.5 first:pt-0 last:pb-0"
            >
              <div className="flex min-w-0 items-start gap-3">
                <span
                  className={cn(
                    'mt-1.5 size-2 shrink-0 rounded-full',
                    live ? 'bg-emerald-500' : 'bg-muted',
                  )}
                  aria-hidden
                />
                <div className="min-w-0">
                  <div className="font-medium">{a.server_name}</div>
                  <div className="truncate text-xs text-muted-foreground">
                    {live
                      ? `Đang kết nối từ ${live.client_ip || 'IP không rõ'} · từ ${formatDateTime(live.connected_at)}`
                      : a.allowed
                        ? `Có quyền${a.granted_at ? ` · cấp lúc ${formatDateTime(a.granted_at)}` : ''}`
                        : 'Không có quyền'}
                  </div>
                </div>
              </div>
              {!personal && (
                <VpnAccessSwitch
                  remoteUserId={detail?.person.remote_user_id ?? 0}
                  serverId={a.server_id}
                  serverName={a.server_name}
                  personName={detail?.person.full_name ?? ''}
                  allowed={a.allowed}
                  syncState={a.sync_state}
                />
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

/** Thẻ "Quyền truy cập máy chủ" đứng riêng (Tổng quan của nhân viên: bản `personal` không có công tắc). */
export function VpnPersonAccessCard({
  detail,
  className,
  personal = false,
}: VpnPersonAccessCardProps) {
  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="text-base">
          {personal ? 'Máy chủ của tôi' : 'Quyền truy cập máy chủ'}
        </CardTitle>
        <CardDescription>
          {personal
            ? 'Máy chủ kế toán bạn được nối VPN tới. Cần thêm máy chủ thì báo kế toán trưởng hoặc quản trị.'
            : 'Máy chủ kế toán người này được nối VPN tới, và máy chủ đang kết nối lúc này.'}
        </CardDescription>
      </CardHeader>
      <CardContent>
        <VpnPersonAccessList detail={detail} personal={personal} />
      </CardContent>
    </Card>
  )
}
