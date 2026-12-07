import { LogIn, LogOut, Plug, PlugZap, Unplug, WifiOff } from 'lucide-react'
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnActivityItem, VpnActivityTone } from '../utils/vpn-activity'
import { formatDuration } from '../utils/vpn-format'

const DOT: Record<VpnActivityTone, string> = {
  live: 'bg-emerald-500',
  alert: 'bg-destructive',
  done: 'bg-muted-foreground',
}

function iconOf(item: VpnActivityItem) {
  if (item.kind === 'login') return LogIn
  if (item.kind === 'logout') return item.tone === 'alert' ? WifiOff : LogOut
  return item.tone === 'live' ? PlugZap : item.tone === 'alert' ? Unplug : Plug
}

interface VpnActivityTimelineProps {
  items: VpnActivityItem[]
  /** Chỗ cắm nút thao tác cuối dòng (vd Ngắt phiên) — trang quyết định dòng nào có nút; danh sách chỉ bày. */
  renderAction?: (item: VpnActivityItem) => ReactNode
}

/**
 * Danh sách dòng hoạt động theo khuôn webvpn (`features/activity/components/*-timeline-item.tsx`): chấm màu theo trạng
 * thái, động từ đứng đầu, dòng dưới là giờ · IP · thiết bị. Dòng có `person` (màn Hoạt động chung) thì mở đầu bằng tên
 * người — bấm sang trang chi tiết người đó. Dùng chung cho thẻ ở trang chi tiết một người và màn Hoạt động.
 */
export function VpnActivityTimeline({ items, renderAction }: VpnActivityTimelineProps) {
  return (
    <ul>
      {items.map((item) => {
        const Icon = iconOf(item)
        return (
          <li key={item.key} className="flex gap-3 border-b py-2.5 last:border-b-0">
            <span className={cn('mt-1.5 size-2 shrink-0 rounded-full', DOT[item.tone])} aria-hidden />
            <div className="min-w-0 flex-1">
              <p className="text-sm">
                <Icon className="mr-1 inline size-3.5 text-muted-foreground" aria-hidden />
                {item.person && (
                  <>
                    <Link
                      to={appRoutes.accounting.vpnPerson(item.person.remote_user_id)}
                      className="font-medium hover:underline"
                    >
                      {item.person.full_name || item.person.employee_code}
                    </Link>
                    {' — '}
                  </>
                )}
                {item.verb}
                {item.target && <span className="font-medium"> {item.target}</span>}
                {item.durationSeconds != null && (
                  <span className="text-muted-foreground">
                    {' · thời gian truy cập '}
                    {formatDuration(item.durationSeconds)}
                  </span>
                )}
              </p>
              <p className="truncate text-xs text-muted-foreground">
                {formatDateTime(item.at)}
                {item.ip && ` · ${item.ip}`}
                {item.device && ` · ${item.device}`}
              </p>
            </div>
            {renderAction?.(item)}
          </li>
        )
      })}
    </ul>
  )
}
