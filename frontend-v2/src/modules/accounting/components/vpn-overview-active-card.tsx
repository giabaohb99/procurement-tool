import { PlugZap } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { formatDateTime, formatRelativeTime } from '@/shared/utils/format-date'
import type { VpnActiveSession } from '../types/vpn'
import { getVpnSessionLabel } from '../utils/vpn-session-label'
import { VpnKillSessionButton } from './vpn-kill-session-button'

interface VpnOverviewActiveCardProps {
  sessions: VpnActiveSession[]
  total: number
  isLoading: boolean
}

/**
 * Khối "Đang kết nối" của trang Tổng quan — như bảng thiết bị trực tuyến ở trang chủ webvpn: ai đang nối máy chủ nào, từ
 * bao lâu, IP nào. Bấm tên mở chi tiết người đó. Máy chủ chỉ trả 10 phiên mới nhất; `total` là số thật. Người có
 * `vpn_session.write` thấy thêm nút Ngắt ở từng dòng.
 */
export function VpnOverviewActiveCard({ sessions, total, isLoading }: VpnOverviewActiveCardProps) {
  return (
    <Card className="gap-0 py-0">
      <CardHeader className="flex flex-row items-center justify-between border-b px-4 py-3 [.border-b]:pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <span className="relative flex size-2">
            {total > 0 && <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400 opacity-75" />}
            <span className="relative inline-flex size-2 rounded-full bg-emerald-500" />
          </span>
          Đang kết nối
          {!isLoading && <span className="text-sm font-normal text-muted-foreground">({total})</span>}
        </CardTitle>
        <Link to={appRoutes.accounting.vpnSessions} className="text-sm text-primary hover:underline">
          Xem hoạt động
        </Link>
      </CardHeader>
      <CardContent className="px-4">
        {isLoading ? (
          <p className="py-8 text-center text-sm text-muted-foreground">Đang tải…</p>
        ) : sessions.length === 0 ? (
          <p className="flex flex-col items-center gap-2 py-8 text-center text-sm text-muted-foreground">
            <PlugZap className="size-6" aria-hidden />
            Không ai đang kết nối máy chủ kế toán.
          </p>
        ) : (
          <ul>
            {sessions.map((s) => (
              <li key={s.id} className="flex items-center gap-3 border-b py-2.5 last:border-b-0">
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm">
                    {s.person ? (
                      <Link
                        to={appRoutes.accounting.vpnPerson(s.person.remote_user_id)}
                        className="font-medium hover:underline"
                      >
                        {s.person.full_name || s.person.employee_code}
                      </Link>
                    ) : (
                      <span className="text-muted-foreground">Không rõ người dùng</span>
                    )}
                    <span className="text-muted-foreground"> — </span>
                    <span className="font-medium">{s.server_name}</span>
                  </p>
                  <p className="truncate text-xs text-muted-foreground">
                    {[s.client_ip, s.device_name].filter(Boolean).join(' · ')}
                  </p>
                </div>
                <span className="shrink-0 text-xs text-muted-foreground" title={formatDateTime(s.connected_at)}>
                  {formatRelativeTime(s.connected_at)}
                </span>
                <VpnKillSessionButton
                  sessionId={s.id}
                  label={getVpnSessionLabel(s.person, s.server_name)}
                />
              </li>
            ))}
          </ul>
        )}
        {!isLoading && total > sessions.length && (
          <p className="border-t py-2 text-center text-xs text-muted-foreground">
            và {total - sessions.length} phiên khác
          </p>
        )}
      </CardContent>
    </Card>
  )
}
