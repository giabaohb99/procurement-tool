import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnOnlinePerson } from '../types/vpn'
import { formatDuration, getOpenSessionSeconds, getInitials } from '../utils/vpn-format'
import { getVpnSessionLabel } from '../utils/vpn-session-label'
import { VpnBlockIpButton } from './vpn-block-ip-button'
import { VpnKillAllButton } from './vpn-kill-all-button'
import { VpnKillSessionButton } from './vpn-kill-session-button'

interface VpnOnlinePersonRowProps {
  person: VpnOnlinePerson
  /** Mốc đồng hồ của khối (nhảy mỗi 30 giây) để tính thời gian online / đã nối. */
  now: number
  /** IP của người này đang nằm trong danh sách chặn. */
  blocked: boolean
}

/** "HH:MM" theo giờ máy người xem; rỗng nếu không có giờ. */
function clock(value: string): string {
  const t = Date.parse(value)
  return Number.isNaN(t)
    ? ''
    : new Date(t).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })
}

/**
 * Một người ở khối Giám sát truy cập: DÒNG CHA (tên + mã NV + phòng ban, máy đang dùng · IP · online bao lâu, thao tác
 * nhanh Chặn IP + Ngắt tất cả) và các DÒNG CON — mỗi máy chủ đang nối một dòng có giờ nối, thời gian và nút Ngắt riêng
 * (anh Được 08/12/2026: "hiển thị 1 user kèm máy chủ mà họ truy cập cho dễ nhìn").
 */
export function VpnOnlinePersonRow({ person: p, now, blocked }: VpnOnlinePersonRowProps) {
  const name = p.person?.full_name || p.person?.employee_code || 'Không rõ người dùng'
  const online = formatDuration(getOpenSessionSeconds(p.since, now))
  return (
    <li className="px-4 py-3">
      <div className="flex flex-wrap items-start gap-3">
        <span className="relative mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-semibold text-primary">
          {getInitials(name)}
          <span
            className="absolute -right-0.5 -bottom-0.5 size-2.5 rounded-full border-2 border-card bg-emerald-500"
            aria-hidden
          />
        </span>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-baseline gap-x-2">
            {p.person ? (
              <Link
                to={appRoutes.accounting.vpnPerson(p.remote_user_id)}
                className="font-semibold hover:underline"
              >
                {name}
              </Link>
            ) : (
              <span className="font-semibold text-muted-foreground">{name}</span>
            )}
            <span className="text-xs text-muted-foreground">
              {[p.person?.employee_code, p.person?.department_name].filter(Boolean).join(' · ')}
            </span>
          </div>
          <div className="text-xs text-muted-foreground">
            <span title={p.device_name}>{p.device_label || 'Không rõ máy'}</span>
            {p.client_ip && <span className="font-mono"> · {p.client_ip}</span>}
            {online && <span title={`Từ ${formatDateTime(p.since)}`}> · online {online}</span>}
          </div>
        </div>
        <div className="ml-auto flex shrink-0 items-center gap-1">
          {p.client_ip && <VpnBlockIpButton ip={p.client_ip} blocked={blocked} />}
          <VpnKillAllButton sessionIds={p.servers.map((s) => s.session_id)} personName={name} />
        </div>
      </div>

      {p.servers.length === 0 ? (
        <p className="mt-2 ml-12 text-xs text-muted-foreground">Mở app, chưa nối máy chủ nào</p>
      ) : (
        <ul className="mt-2 ml-12 border-l pl-3">
          {p.servers.map((s) => (
            <li key={s.session_id} className="flex items-center gap-3 py-1">
              <span className="min-w-28 text-sm font-medium">{s.server_name || '—'}</span>
              <span
                className="text-xs text-muted-foreground"
                title={formatDateTime(s.connected_at)}
              >
                nối {clock(s.connected_at)} ·{' '}
                {formatDuration(getOpenSessionSeconds(s.connected_at, now))}
              </span>
              <span className="ml-auto">
                <VpnKillSessionButton
                  sessionId={s.session_id}
                  label={getVpnSessionLabel(p.person, s.server_name)}
                />
              </span>
            </li>
          ))}
        </ul>
      )}
    </li>
  )
}
