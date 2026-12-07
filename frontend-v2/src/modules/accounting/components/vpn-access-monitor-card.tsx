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
import type { VpnActiveSession } from '../types/vpn'
import { formatDuration, getOpenSessionSeconds } from '../utils/vpn-format'
import { normalizeVpnIp } from '../utils/vpn-ip'
import { getVpnSessionLabel } from '../utils/vpn-session-label'
import { VpnBlockIpButton } from './vpn-block-ip-button'
import { VpnBlockedIpDialog } from './vpn-blocked-ip-dialog'
import { VpnKillSessionButton } from './vpn-kill-session-button'

const HEADERS = ['Mã NV', 'Họ tên', 'Máy chủ', 'IP truy cập', 'Thời gian truy cập', '']
//  Cột "Thời gian truy cập" tự nhảy theo đồng hồ, không đợi lượt nạp lại của trang.
const TICK_MS = 30_000

interface VpnAccessMonitorCardProps {
  sessions: VpnActiveSession[]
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
 * Khối "Giám sát truy cập" của trang Tổng quan — theo bảng cùng tên ở trang chủ webvpn (anh Được 07/12/2026: *"có thêm
 * phần giám sát truy cập chứ nhỉ, ở trang đó anh có thể ngắt trực tiếp luôn"*): ai đang nối máy chủ nào, từ IP nào, được
 * bao lâu; người có `vpn_session.write` ngắt phiên và chặn IP ngay trên dòng (bỏ chặn ở hộp "IP bị chặn" đầu khối). Luôn hiện, kể cả khi không ai đang nối. Dữ liệu là bản
 * gương webvpn — ngắt xong vài giây dòng mới mất. Máy chủ trả tối đa 50 phiên; `total` là số thật.
 */
export function VpnAccessMonitorCard({ sessions, total, isLoading, isFetching, onRefresh }: VpnAccessMonitorCardProps) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), TICK_MS)
    return () => clearInterval(timer)
  }, [])
  const blockedIps = useVpnBlockedIpSet(sessions.length > 0)

  return (
    <Card className="gap-0 py-0">
      <CardHeader className="flex flex-row items-center justify-between border-b px-4 py-3 [.border-b]:pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <span className="relative flex size-2">
            {total > 0 && <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400 opacity-75" />}
            <span className={cn('relative inline-flex size-2 rounded-full', total > 0 ? 'bg-emerald-500' : 'bg-muted-foreground')} />
          </span>
          Giám sát truy cập
          {!isLoading && <span className="text-sm font-normal text-muted-foreground">({total} đang kết nối)</span>}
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
            ) : sessions.length === 0 ? (
              <StateRow>Không có kết nối nào đang hoạt động.</StateRow>
            ) : (
              sessions.map((s) => (
                <TableRow key={s.id}>
                  <TableCell className="pl-4 font-medium whitespace-nowrap">
                    {s.person?.employee_code || '—'}
                    <Badge className="ml-2 bg-emerald-600 text-white hover:bg-emerald-600">Online</Badge>
                  </TableCell>
                  <TableCell>
                    {s.person ? (
                      <Link to={appRoutes.accounting.vpnPerson(s.person.remote_user_id)} className="font-medium hover:underline">
                        {s.person.full_name || s.person.employee_code}
                      </Link>
                    ) : (
                      <span className="text-muted-foreground">Không rõ người dùng</span>
                    )}
                    {s.person?.department_name && (
                      <div className="text-xs text-muted-foreground">{s.person.department_name}</div>
                    )}
                  </TableCell>
                  <TableCell className="font-medium">{s.server_name || '—'}</TableCell>
                  <TableCell>
                    <span className="font-mono text-sm">{s.client_ip || '—'}</span>
                    {s.device_name && <div className="text-xs text-muted-foreground">{s.device_name}</div>}
                  </TableCell>
                  <TableCell className="whitespace-nowrap text-muted-foreground" title={`Từ ${formatDateTime(s.connected_at)}`}>
                    {formatDuration(getOpenSessionSeconds(s.connected_at, now))}
                  </TableCell>
                  <TableCell className="pr-4">
                    <div className="flex items-center justify-end gap-1">
                      {s.client_ip && (
                        <VpnBlockIpButton ip={s.client_ip} blocked={blockedIps.has(normalizeVpnIp(s.client_ip))} />
                      )}
                      <VpnKillSessionButton sessionId={s.id} label={getVpnSessionLabel(s.person, s.server_name)} />
                    </div>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
        {!isLoading && total > sessions.length && (
          <p className="border-t py-2 text-center text-xs text-muted-foreground">
            và {total - sessions.length} phiên khác —{' '}
            <Link to={appRoutes.accounting.vpnSessions} className="text-primary hover:underline">
              xem ở Phiên kết nối
            </Link>
          </p>
        )}
      </CardContent>
    </Card>
  )
}
