import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Checkbox } from '@/shared/ui/checkbox'
import { formatDateTime } from '@/shared/utils/format-date'
import { shortCompanyName } from '@/shared/utils/short-company-name'
import type { VpnAccessRow, VpnServer } from '../types/vpn'
import { getInitials } from '../utils/vpn-format'
import { getVpnSessionLabel } from '../utils/vpn-session-label'
import { VpnAccessSwitch } from './vpn-access-switch'
import { VpnKillSessionButton } from './vpn-kill-session-button'

interface VpnServerPersonCardProps {
  row: VpnAccessRow
  server: Pick<VpnServer, 'id' | 'name'>
  /** Có ô tick chọn để thu quyền HÀNG LOẠT (người có quyền ghi). Không truyền = không có ô tick. */
  selected?: boolean
  onToggleSelected?: () => void
}

/**
 * Một người ở tab **Người có quyền** của trang chi tiết máy chủ, dạng THẺ cho điện thoại (duoc-CR-806, 10/12/2026 — anh
 * Được: "tab này làm dạng card"). Bảng 7 cột (~1300px) trên máy 390px chỉ thấy Mã NV + nửa Họ tên, còn công tắc quyền và
 * nút Ngắt nằm sau cuộn ngang.
 *
 * Dòng đầu: tên (liên kết sang chi tiết nhân sự) + công tắc quyền máy này ở mép phải; dòng phụ: mã NV · phòng ban · công
 * ty rút gọn. Đang kết nối thì thêm một dải xanh: IP · thiết bị · giờ nối + nút Ngắt.
 *
 * Thẻ KHÔNG là một nút bấm lớn (bảng của tab không truyền `onRowClick`): bên trong có ô tick, công tắc và nút Ngắt.
 */
export function VpnServerPersonCard({
  row,
  server,
  selected,
  onToggleSelected,
}: VpnServerPersonCardProps) {
  const company = row.company_name ? shortCompanyName(row.company_name) : ''
  const meta = [row.employee_code, row.department_name, company].filter(Boolean).join(' · ')
  const cell = row.cells[String(server.id)]
  const session = row.session

  return (
    <div className="flex gap-3">
      {onToggleSelected && (
        <Checkbox
          className="mt-2.5"
          checked={Boolean(selected)}
          onCheckedChange={onToggleSelected}
          aria-label={`Chọn ${row.full_name}`}
        />
      )}
      <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-semibold text-primary">
        {getInitials(row.full_name)}
      </span>

      <div className="min-w-0 flex-1 space-y-2">
        <div className="flex min-w-0 items-center justify-between gap-3">
          <div className="min-w-0">
            <Link
              to={appRoutes.accounting.vpnPerson(row.remote_user_id)}
              className="block truncate font-medium text-foreground hover:underline"
            >
              {row.full_name}
            </Link>
            {meta && <span className="block truncate text-xs text-muted-foreground">{meta}</span>}
          </div>
          <VpnAccessSwitch
            remoteUserId={row.remote_user_id}
            serverId={server.id}
            serverName={server.name}
            personName={row.full_name}
            allowed={Boolean(cell?.allowed)}
            syncState={cell?.sync_state}
          />
        </div>

        {session && (
          <div className="flex items-center justify-between gap-2 rounded-md border border-l-2 border-l-emerald-500 bg-emerald-50/50 px-2.5 py-1.5 dark:bg-emerald-950/30">
            <div className="min-w-0 text-xs">
              <span className="flex items-center gap-1.5 font-medium text-emerald-700 dark:text-emerald-300">
                <span className="size-1.5 shrink-0 rounded-full bg-emerald-500" aria-hidden />
                Đang kết nối
              </span>
              <span className="block truncate text-muted-foreground">
                {[session.client_ip, session.device_name].filter(Boolean).join(' · ') || '—'}
              </span>
              <span className="block text-muted-foreground">
                Từ {formatDateTime(session.connected_at)}
              </span>
            </div>
            <VpnKillSessionButton
              sessionId={session.id}
              label={getVpnSessionLabel(row, server.name)}
            />
          </div>
        )}
      </div>
    </div>
  )
}
