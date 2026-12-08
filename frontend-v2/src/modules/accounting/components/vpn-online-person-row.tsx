import { ChevronRight, Server } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { TableCell, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { VPN_ONLINE_COLUMNS } from '../config/vpn-online-columns'
import type { VpnOnlinePerson } from '../types/vpn'
import { formatDuration, getOpenSessionSeconds } from '../utils/vpn-format'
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
 * Một người ở bảng Giám sát truy cập (anh Được 08/12/2026: "hiển thị theo kiểu table, có đóng mở accordion"): DÒNG CHA
 * gọn một hàng — Mã NV · Họ tên (+ phòng ban) · Thiết bị · IP · tên các máy chủ đang nối · online bao lâu · thao tác nhanh
 * Chặn IP + Ngắt tất cả. Bấm dòng (hoặc mũi tên) mở các DÒNG CON: mỗi máy chủ một dòng có giờ nối, thời gian, nút Ngắt.
 */
export function VpnOnlinePersonRow({
  person: p,
  now,
  blocked,
  open,
  onToggle,
}: VpnOnlinePersonRowProps) {
  const name = p.person?.full_name || p.person?.employee_code || 'Không rõ người dùng'
  const hasServers = p.servers.length > 0
  return (
    <>
      <TableRow
        className={cn('cursor-pointer', open && 'bg-muted/40')}
        onClick={onToggle}
        aria-expanded={open}
      >
        <TableCell className="w-8 pl-3">
          <ChevronRight
            className={cn('size-4 text-muted-foreground transition-transform', open && 'rotate-90')}
            aria-hidden
          />
        </TableCell>
        <TableCell className="font-medium whitespace-nowrap">
          <span
            className="mr-1.5 inline-block size-2 rounded-full bg-emerald-500"
            aria-label="Online"
          />
          {p.person?.employee_code || '—'}
        </TableCell>
        <TableCell>
          {p.person ? (
            <Link
              to={appRoutes.accounting.vpnPerson(p.remote_user_id)}
              className="font-medium hover:underline"
              onClick={(e) => e.stopPropagation()}
            >
              {name}
            </Link>
          ) : (
            <span className="text-muted-foreground">{name}</span>
          )}
          {p.person?.department_name && (
            <div className="text-xs text-muted-foreground">{p.person.department_name}</div>
          )}
        </TableCell>
        <TableCell className="whitespace-nowrap" title={p.device_name}>
          {p.device_label || '—'}
        </TableCell>
        <TableCell className="font-mono text-sm whitespace-nowrap">{p.client_ip || '—'}</TableCell>
        <TableCell>
          {hasServers ? (
            //  Chỉ SỐ máy đang nối (anh Được 08/12/2026: "count số máy chủ đang kết nối"); tên từng máy ở dòng con, rê chuột
            //  vào ô cũng thấy.
            <span
              className="inline-flex items-center rounded-full bg-emerald-50 px-2.5 py-0.5 text-sm font-medium text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300"
              title={p.servers.map((s) => s.server_name).join(', ')}
            >
              {p.servers.length} máy chủ
            </span>
          ) : (
            <span className="text-sm text-muted-foreground">0 máy chủ</span>
          )}
        </TableCell>
        <TableCell
          className="whitespace-nowrap text-muted-foreground"
          title={`Từ ${formatDateTime(p.since)}`}
        >
          {formatDuration(getOpenSessionSeconds(p.since, now)) || '—'}
        </TableCell>
        <TableCell className="pr-4" onClick={(e) => e.stopPropagation()}>
          <div className="flex items-center justify-end gap-1">
            {p.client_ip && <VpnBlockIpButton ip={p.client_ip} blocked={blocked} />}
            <VpnKillAllButton sessionIds={p.servers.map((s) => s.session_id)} personName={name} />
          </div>
        </TableCell>
      </TableRow>

      {open &&
        (hasServers ? (
          //  Dòng con là DÒNG THẬT của bảng, thẳng cột với dòng cha (anh Được 08/12/2026: "phần con cũng làm UI hạp với
          //  table"): máy chủ dưới cột Họ tên, giờ nối dưới Thiết bị, trạng thái dưới Máy chủ đang nối, thời gian dưới
          //  Online, nút Ngắt dưới cột thao tác.
          p.servers.map((s, i) => (
            <TableRow key={s.session_id} className="bg-muted/30 hover:bg-muted/40">
              <TableCell />
              <TableCell className="py-2 text-right text-muted-foreground" aria-hidden>
                {i === p.servers.length - 1 ? '└' : '├'}
              </TableCell>
              <TableCell className="py-2">
                <span className="inline-flex items-center gap-1.5 text-sm font-medium">
                  <Server className="size-3.5 text-muted-foreground" aria-hidden />
                  {s.server_name || '—'}
                </span>
              </TableCell>
              <TableCell
                className="py-2 text-sm whitespace-nowrap text-muted-foreground"
                title={formatDateTime(s.connected_at)}
              >
                nối lúc {clock(s.connected_at)}
              </TableCell>
              <TableCell />
              <TableCell className="py-2">
                <span className="inline-flex items-center gap-1.5 text-xs text-emerald-700 dark:text-emerald-300">
                  <span className="size-1.5 rounded-full bg-emerald-500" aria-hidden />
                  Đang nối
                </span>
              </TableCell>
              <TableCell className="py-2 text-sm whitespace-nowrap text-muted-foreground">
                {formatDuration(getOpenSessionSeconds(s.connected_at, now)) || '—'}
              </TableCell>
              <TableCell className="py-2 pr-4">
                <div className="flex justify-end">
                  <VpnKillSessionButton
                    sessionId={s.session_id}
                    label={getVpnSessionLabel(p.person, s.server_name)}
                  />
                </div>
              </TableCell>
            </TableRow>
          ))
        ) : (
          <TableRow className="bg-muted/30 hover:bg-muted/30">
            <TableCell />
            <TableCell className="py-2 text-right text-muted-foreground" aria-hidden>
              └
            </TableCell>
            <TableCell
              colSpan={VPN_ONLINE_COLUMNS.length - 2}
              className="py-2 text-sm text-muted-foreground"
            >
              Mở app, chưa nối máy chủ nào
            </TableCell>
          </TableRow>
        ))}
    </>
  )
}
