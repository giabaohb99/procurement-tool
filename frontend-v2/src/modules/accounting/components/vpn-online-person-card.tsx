import { ChevronRight, Server } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnOnlinePerson } from '../types/vpn'
import { formatDuration, getOpenSessionSeconds } from '../utils/vpn-format'
import { getVpnSessionLabel } from '../utils/vpn-session-label'
import { VpnBlockIpButton } from './vpn-block-ip-button'
import { VpnKillAllButton } from './vpn-kill-all-button'
import { VpnKillSessionButton } from './vpn-kill-session-button'

interface VpnOnlinePersonCardProps {
  person: VpnOnlinePerson
  /** Mốc đồng hồ của khối (nhảy mỗi 30 giây) để tính thời gian online / đã nối. */
  now: number
  /** IP của người này đang nằm trong danh sách chặn. */
  blocked: boolean
  open: boolean
  onToggle: () => void
}

/** "HH:MM" theo giờ máy người xem; rỗng nếu không có giờ. */
function clock(value: string): string {
  const t = Date.parse(value)
  return Number.isNaN(t)
    ? ''
    : new Date(t).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })
}

/**
 * Một người ở khối Giám sát truy cập, dạng THẺ cho điện thoại (duoc-CR-806, 10/12/2026 — anh Được: "chỗ này hiển thị
 * dạng card"). Cùng dữ liệu và cùng thao tác với dòng bảng `VpnOnlinePersonRow` (bảng 8 cột trên máy 390px phải cuộn
 * ngang mới thấy cột Online và nút Ngắt).
 *
 * Thẻ KHÔNG phải một nút lớn (khác thẻ danh sách của `DataTable`): bên trong có ba loại nút (Chặn IP, Ngắt tất cả, Ngắt
 * từng máy) và một liên kết tên người — lồng nút vào nút là HTML sai. Nên chỉ nút "N máy chủ" mới bung / gập danh sách.
 */
export function VpnOnlinePersonCard({
  person: p,
  now,
  blocked,
  open,
  onToggle,
}: VpnOnlinePersonCardProps) {
  const name = p.person?.full_name || p.person?.employee_code || 'Không rõ người dùng'
  const hasServers = p.servers.length > 0
  const identity = [p.person?.employee_code, p.person?.department_name].filter(Boolean).join(' · ')
  const device = [p.device_label, p.client_ip].filter(Boolean).join(' · ')

  return (
    <div className={cn('space-y-2 px-4 py-3', open && 'bg-muted/30')}>
      <div className="flex min-w-0 items-start justify-between gap-2">
        <div className="flex min-w-0 items-center gap-2">
          <span className="size-2 shrink-0 rounded-full bg-emerald-500" aria-label="Online" />
          {p.person ? (
            <Link
              to={appRoutes.accounting.vpnPerson(p.remote_user_id)}
              className="truncate font-medium hover:underline"
            >
              {name}
            </Link>
          ) : (
            <span className="truncate text-muted-foreground">{name}</span>
          )}
        </div>
        <span
          className="shrink-0 text-xs whitespace-nowrap text-muted-foreground"
          title={`Từ ${formatDateTime(p.since)}`}
        >
          {formatDuration(getOpenSessionSeconds(p.since, now)) || '—'}
        </span>
      </div>

      {identity && <p className="truncate text-xs text-muted-foreground">{identity}</p>}
      {device && (
        <p className="truncate font-mono text-xs text-muted-foreground" title={p.device_name}>
          {device}
        </p>
      )}

      <div className="flex flex-wrap items-center justify-between gap-2">
        <button
          type="button"
          onClick={onToggle}
          aria-expanded={open}
          className={cn(
            'inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-sm font-medium',
            hasServers
              ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300'
              : 'bg-muted text-muted-foreground',
          )}
        >
          {p.servers.length} máy chủ
          <ChevronRight className={cn('size-3.5 transition-transform', open && 'rotate-90')} aria-hidden />
        </button>
        <div className="flex items-center gap-1">
          {p.client_ip && <VpnBlockIpButton ip={p.client_ip} blocked={blocked} />}
          <VpnKillAllButton sessionIds={p.servers.map((s) => s.session_id)} personName={name} />
        </div>
      </div>

      {open &&
        (hasServers ? (
          <ul className="divide-y rounded-md border border-l-2 border-l-emerald-400/70 bg-background">
            {p.servers.map((s) => (
              <li key={s.session_id} className="flex items-center justify-between gap-2 px-3 py-2">
                <div className="min-w-0">
                  <span className="flex min-w-0 items-center gap-1.5 text-sm font-medium">
                    <Server className="size-3.5 shrink-0 text-muted-foreground" aria-hidden />
                    <span className="truncate">{s.server_name || '—'}</span>
                  </span>
                  <span className="text-xs text-muted-foreground" title={formatDateTime(s.connected_at)}>
                    nối lúc {clock(s.connected_at)} ·{' '}
                    {formatDuration(getOpenSessionSeconds(s.connected_at, now)) || '—'}
                  </span>
                </div>
                <VpnKillSessionButton
                  sessionId={s.session_id}
                  label={getVpnSessionLabel(p.person, s.server_name)}
                />
              </li>
            ))}
          </ul>
        ) : (
          <p className="rounded-md border border-l-2 border-l-emerald-400/70 px-3 py-2 text-sm text-muted-foreground">
            Mở app, chưa nối máy chủ nào
          </p>
        ))}
    </div>
  )
}
