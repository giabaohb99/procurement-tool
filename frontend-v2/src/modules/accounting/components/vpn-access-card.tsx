import { ChevronRight } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Checkbox } from '@/shared/ui/checkbox'
import { cn } from '@/shared/utils/cn'
import { shortCompanyName } from '@/shared/utils/short-company-name'
import type { VpnAccessMatrix, VpnAccessRow } from '../types/vpn'
import { getInitials } from '../utils/vpn-format'
import { VpnAccessSwitch } from './vpn-access-switch'

/** Số máy chủ hiện sẵn trên thẻ (2 hàng của lưới 2 cột); còn lại sau nút "+N máy chủ khác". */
const VISIBLE_SERVERS = 4

interface VpnAccessCardProps {
  row: VpnAccessRow
  servers: VpnAccessMatrix['servers']
  /** Có ô tick chọn để cấp / thu quyền HÀNG LOẠT (người có quyền ghi). Không truyền = không có ô tick. */
  selected?: boolean
  onToggleSelected?: () => void
}

/**
 * Một nhân sự ở màn Quyền kết nối, dạng THẺ cho điện thoại (duoc-CR-806, 10/12/2026 — anh Được: "biến table thành card").
 * Bảng là ma trận người × máy chủ (~1100px): trên máy 390px chỉ thấy Mã NV + Họ tên, còn công tắc quyền — thứ duy nhất
 * người ta vào màn này để gạt — nằm sau một lượt cuộn ngang.
 *
 * ⚠️ Bản đầu bọc mỗi máy chủ trong một HỘP VIỀN — hai hộp lặp lại trên mọi thẻ thành một rừng ô vuông, bị chê "xấu"
 * ngay lượt xem đầu. Nay: công tắc nằm trên MỘT hàng mảnh, thụt thẳng dưới tên (cùng mép chữ), không viền; huy hiệu
 * "n/N máy chủ" cạnh tên để lướt là biết ai đang có quyền; tên công ty rút gọn (bỏ "CÔNG TY TNHH…").
 *
 * ⚠️ Thẻ KHÔNG được là một nút bấm lớn: trong thẻ có công tắc từng máy chủ và ô tick chọn hàng loạt, lồng vào nút là
 * HTML sai và gạt công tắc lại mở luôn trang chi tiết. Nên trang KHÔNG truyền `onRowClick` cho bảng ở khổ hẹp (bảng dựng
 * thẻ thành khối thường), và đường sang chi tiết là liên kết ở TÊN người.
 */
export function VpnAccessCard({ row, servers, selected, onToggleSelected }: VpnAccessCardProps) {
  const company = row.company_name ? shortCompanyName(row.company_name) : ''
  const meta = [row.employee_code, row.department_name, company].filter(Boolean).join(' · ')
  const allowedCount = servers.filter((s) => row.cells[String(s.id)]?.allowed).length
  const [expanded, setExpanded] = useState(false)
  const shownServers = expanded ? servers : servers.slice(0, VISIBLE_SERVERS)
  const hiddenCount = servers.length - VISIBLE_SERVERS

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
        <Link
          to={appRoutes.accounting.vpnPerson(row.remote_user_id)}
          className="flex min-w-0 items-start justify-between gap-2"
        >
          <span className="min-w-0">
            <span className="flex min-w-0 items-center gap-2">
              <span className="truncate font-medium text-foreground">{row.full_name}</span>
              {servers.length > 0 && (
                <span
                  className={cn(
                    'shrink-0 rounded-full px-1.5 py-px text-[11px] font-medium tabular-nums',
                    allowedCount > 0
                      ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300'
                      : 'bg-muted text-muted-foreground',
                  )}
                >
                  {allowedCount}/{servers.length} máy chủ
                </span>
              )}
            </span>
            {meta && <span className="block truncate text-xs text-muted-foreground">{meta}</span>}
          </span>
          <ChevronRight className="mt-0.5 size-4 shrink-0 text-muted-foreground" aria-hidden />
        </Link>

        {servers.length > 0 && (
          //  Lưới 2 cột thẳng hàng (tên máy trái — dài thì xuống tối đa 2 dòng, KHÔNG cắt "…": "Máy ảo C…" / "Máy ảo K…" không
          //  phân biệt được hai máy — công tắc phải) — nhiều máy chủ thì hàng ngang gãy so le. Quá
          //  `VISIBLE_SERVERS` máy thì chỉ hiện chừng đó + nút bung; thứ tự giữ đúng cột của bảng để thẻ nào cũng
          //  cùng vị trí, lướt danh sách là dóng được (duoc-CR-806, anh Được: "lỡ có nhiều máy chủ thì hiển thị sao").
          <div className="grid grid-cols-2 gap-x-4 gap-y-1.5">
            {shownServers.map((s) => (
              <span
                key={s.id}
                className="flex min-w-0 items-center justify-between gap-2 text-xs text-muted-foreground"
              >
                <span className="line-clamp-2 leading-tight break-words" title={s.name}>
                  {s.name}
                </span>
                <VpnAccessSwitch
                  remoteUserId={row.remote_user_id}
                  serverId={s.id}
                  serverName={s.name}
                  personName={row.full_name}
                  allowed={Boolean(row.cells[String(s.id)]?.allowed)}
                  syncState={row.cells[String(s.id)]?.sync_state}
                />
              </span>
            ))}
            {hiddenCount > 0 && (
              <button
                type="button"
                className="col-span-2 justify-self-start text-xs font-medium text-primary hover:underline"
                onClick={() => setExpanded((v) => !v)}
                aria-expanded={expanded}
              >
                {expanded ? 'Thu gọn' : `+${hiddenCount} máy chủ khác`}
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
