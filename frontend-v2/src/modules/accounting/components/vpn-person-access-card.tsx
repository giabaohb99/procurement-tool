import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnPersonDetail } from '../types/vpn'
import { VpnAccessSwitch } from './vpn-access-switch'

interface VpnPersonAccessCardProps {
  detail: VpnPersonDetail | undefined
  className?: string
  /** Bản "Máy chủ của tôi" ở Tổng quan của nhân viên: không có công tắc, chữ nói theo ngôi thứ nhất. */
  personal?: boolean
}

/**
 * Thẻ "Quyền truy cập máy chủ" — như webvpn: mỗi máy chủ một dòng có công tắc; thêm chấm xanh + IP khi người đó ĐANG
 * kết nối máy chủ đó. Gạt công tắc = ghi ERP + chờ gửi sang webvpn (dùng chung `VpnAccessSwitch` với ma trận).
 */
export function VpnPersonAccessCard({ detail, className, personal = false }: VpnPersonAccessCardProps) {
  const active = detail?.active_sessions ?? []
  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="text-base">{personal ? 'Máy chủ của tôi' : 'Quyền truy cập máy chủ'}</CardTitle>
        <CardDescription>
          {personal
            ? 'Máy chủ kế toán bạn được nối VPN tới. Cần thêm máy chủ thì báo kế toán trưởng hoặc quản trị.'
            : 'Máy chủ kế toán người này được nối VPN tới, và máy chủ đang kết nối lúc này.'}
        </CardDescription>
      </CardHeader>
      <CardContent className="divide-y">
        {(detail?.access ?? []).map((a) => {
          const live = active.find((s) => s.server_name === a.server_name)
          return (
            <div key={a.server_id} className="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0">
              <div className="flex min-w-0 items-start gap-3">
                <span
                  className={cn('mt-1.5 size-2 shrink-0 rounded-full', live ? 'bg-emerald-500' : 'bg-muted')}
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
        {detail && detail.access.length === 0 && (
          <p className="py-6 text-center text-sm text-muted-foreground">
            {personal ? 'Bạn chưa được cấp quyền vào máy chủ kế toán nào.' : 'Chưa có máy chủ nào.'}
          </p>
        )}
      </CardContent>
    </Card>
  )
}
