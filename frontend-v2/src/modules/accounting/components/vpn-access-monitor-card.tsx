import { RefreshCw } from 'lucide-react'
import type { ReactNode } from 'react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { useVpnBlockedIpSet } from '../hooks/use-vpn-admin'
import type { VpnOnlinePerson } from '../types/vpn'
import { formatDuration, getOpenSessionSeconds } from '../utils/vpn-format'
import { normalizeVpnIp } from '../utils/vpn-ip'
import { getVpnSessionLabel } from '../utils/vpn-session-label'
import { VpnBlockIpButton } from './vpn-block-ip-button'
import { VpnBlockedIpDialog } from './vpn-blocked-ip-dialog'
import { VpnKillAllButton } from './vpn-kill-all-button'
import { VpnKillSessionButton } from './vpn-kill-session-button'

const HEADERS = ['Mã NV', 'Họ tên', 'Thiết bị · IP', 'Máy chủ đang nối', 'Đăng nhập', '']
//  Cột thời gian tự nhảy theo đồng hồ, không đợi lượt nạp lại của trang.
const TICK_MS = 30_000

interface VpnAccessMonitorCardProps {
  people: VpnOnlinePerson[]
  /** Số NGƯỜI đang online thật (danh sách có trần). */
  total: number
  isLoading: boolean
  isFetching: boolean
  onRefresh: () => void
}

function StateRow({ children }: { children: ReactNode }) {
  return (
    <TableRow>
      <TableCell colSpan={HEADERS.length} className="h-24 text-center text-muted-foreground">
        {children}
      </TableCell>
    </TableRow>
  )
}

/**
 * Khối "Giám sát truy cập" của trang Tổng quan — GOM THEO NGƯỜI (anh Được 08/12/2026: "user có quyền vào 3 server ...
 * không biết đang đăng nhập vào server nào, ai; có thao tác nhanh chặn"). Một dòng một người đang online (mở app và / hoặc
 * đang nối máy chủ): tên + phòng ban, máy đang dùng + IP, các máy chủ đang nối (mỗi máy một nhãn kèm thời gian và nút
 * ngắt riêng), giờ đăng nhập; cuối dòng thao tác nhanh **Chặn IP** + **Ngắt tất cả** (người có `vpn_session.write`).
 * Đầu khối: nút **IP bị chặn** (bỏ chặn, chặn có lý do). Dữ liệu là bản gương webvpn — thao tác xong vài giây dòng mới đổi.
 */
export function VpnAccessMonitorCard({
  people,
  total,
  isLoading,
  isFetching,
  onRefresh,
}: VpnAccessMonitorCardProps) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), TICK_MS)
    return () => clearInterval(timer)
  }, [])
  const blockedIps = useVpnBlockedIpSet(people.length > 0)
  const sessionCount = people.reduce((n, p) => n + p.servers.length, 0)

  return (
    <Card className="gap-0 py-0">
      <CardHeader className="flex flex-row items-center justify-between border-b px-4 py-3 [.border-b]:pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <span className="relative flex size-2">
            {total > 0 && (
              <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400 opacity-75" />
            )}
            <span
              className={cn(
                'relative inline-flex size-2 rounded-full',
                total > 0 ? 'bg-emerald-500' : 'bg-muted-foreground',
              )}
            />
          </span>
          Giám sát truy cập
          {!isLoading && (
            <span className="text-sm font-normal text-muted-foreground">
              ({total} người online · {sessionCount} máy chủ đang nối)
            </span>
          )}
        </CardTitle>
        <div className="flex items-center gap-2">
          <VpnBlockedIpDialog />
          <Button variant="outline" size="sm" onClick={onRefresh} disabled={isFetching}>
            <RefreshCw className={cn('size-4', isFetching && 'animate-spin')} aria-hidden />
            Làm mới
          </Button>
        </div>
      </CardHeader>
      <CardContent className="px-0">
        <Table>
          <TableHeader>
            <TableRow>
              {HEADERS.map((h, i) => (
                <TableHead key={h || i} className="first:pl-4 last:pr-4">
                  {h}
                </TableHead>
              ))}
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              <StateRow>Đang tải…</StateRow>
            ) : people.length === 0 ? (
              <StateRow>Không có ai đang mở app hay đang kết nối.</StateRow>
            ) : (
              people.map((p) => {
                const name = p.person?.full_name || p.person?.employee_code || 'Không rõ người dùng'
                return (
                  <TableRow key={p.remote_user_id} className="align-top">
                    <TableCell className="pl-4 font-medium whitespace-nowrap">
                      {p.person?.employee_code || '—'}
                      <Badge className="ml-2 bg-emerald-600 text-white hover:bg-emerald-600">
                        Online
                      </Badge>
                    </TableCell>
                    <TableCell>
                      {p.person ? (
                        <Link
                          to={appRoutes.accounting.vpnPerson(p.remote_user_id)}
                          className="font-medium hover:underline"
                        >
                          {name}
                        </Link>
                      ) : (
                        <span className="text-muted-foreground">{name}</span>
                      )}
                      {p.person?.department_name && (
                        <div className="text-xs text-muted-foreground">
                          {p.person.department_name}
                        </div>
                      )}
                    </TableCell>
                    <TableCell>
                      <div className="font-medium" title={p.device_name}>
                        {p.device_label || '—'}
                      </div>
                      <div className="font-mono text-xs text-muted-foreground">
                        {p.client_ip || '—'}
                      </div>
                    </TableCell>
                    <TableCell>
                      {p.servers.length === 0 ? (
                        <span className="text-sm text-muted-foreground">
                          Mở app, chưa nối máy chủ nào
                        </span>
                      ) : (
                        <div className="flex flex-wrap gap-1.5">
                          {p.servers.map((s) => (
                            <span
                              key={s.session_id}
                              className="inline-flex items-center gap-1 rounded-md border bg-emerald-50 py-0.5 pr-0.5 pl-2 text-xs dark:bg-emerald-950"
                              title={`Nối từ ${formatDateTime(s.connected_at)}`}
                            >
                              <span className="font-medium">{s.server_name || '—'}</span>
                              <span className="text-muted-foreground">
                                {formatDuration(getOpenSessionSeconds(s.connected_at, now))}
                              </span>
                              <VpnKillSessionButton
                                sessionId={s.session_id}
                                label={getVpnSessionLabel(p.person, s.server_name)}
                                compact
                              />
                            </span>
                          ))}
                        </div>
                      )}
                    </TableCell>
                    <TableCell
                      className="whitespace-nowrap text-muted-foreground"
                      title={formatDateTime(p.since)}
                    >
                      {p.since
                        ? `${formatDuration(getOpenSessionSeconds(p.since, now))} trước`
                        : '—'}
                    </TableCell>
                    <TableCell className="pr-4">
                      <div className="flex items-center justify-end gap-1">
                        {p.client_ip && (
                          <VpnBlockIpButton
                            ip={p.client_ip}
                            blocked={blockedIps.has(normalizeVpnIp(p.client_ip))}
                          />
                        )}
                        <VpnKillAllButton
                          sessionIds={p.servers.map((s) => s.session_id)}
                          personName={name}
                        />
                      </div>
                    </TableCell>
                  </TableRow>
                )
              })
            )}
          </TableBody>
        </Table>
        {!isLoading && total > people.length && (
          <p className="border-t py-2 text-center text-xs text-muted-foreground">
            và {total - people.length} người khác — xem ở{' '}
            <Link to={appRoutes.accounting.vpnSessions} className="text-primary hover:underline">
              Phiên kết nối
            </Link>
          </p>
        )}
      </CardContent>
    </Card>
  )
}
