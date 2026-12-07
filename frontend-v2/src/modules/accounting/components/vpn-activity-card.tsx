import { History, LogIn, LogOut, Plug, PlugZap, Unplug, WifiOff } from 'lucide-react'
import { useMemo, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { VpnPersonAppSession, VpnPersonSession } from '../types/vpn'
import { buildVpnActivity, type VpnActivityItem, type VpnActivityTone } from '../utils/vpn-activity'
import { formatDuration } from '../utils/vpn-format'

const PAGE = 15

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

interface VpnActivityCardProps {
  sessions: VpnPersonSession[] | null | undefined
  appSessions: VpnPersonAppSession[] | null | undefined
  isLoading: boolean
  className?: string
}

/**
 * Thẻ "Hoạt động" — dòng thời gian gộp kết nối máy chủ + đăng nhập / đăng xuất app, theo khuôn webvpn
 * (`features/activity/components/*-timeline-item.tsx`): chấm màu theo trạng thái, động từ đứng đầu, dòng dưới là giờ · IP.
 */
export function VpnActivityCard({ sessions, appSessions, isLoading, className }: VpnActivityCardProps) {
  const [shown, setShown] = useState(PAGE)
  const items = useMemo(() => buildVpnActivity(sessions, appSessions), [sessions, appSessions])
  const noPermission = !isLoading && sessions === null

  return (
    <Card className={cn('gap-0 py-4', className)}>
      <CardHeader className="border-b px-4 [.border-b]:pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <History className="size-4 text-muted-foreground" aria-hidden />
          Hoạt động
          {!isLoading && !noPermission && <span className="text-sm font-normal text-muted-foreground">({items.length})</span>}
        </CardTitle>
      </CardHeader>
      <CardContent className="px-4 pt-1">
        {isLoading ? (
          <p className="py-8 text-center text-sm text-muted-foreground">Đang tải…</p>
        ) : noPermission ? (
          <p className="py-8 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem phiên kết nối.</p>
        ) : items.length === 0 ? (
          <p className="py-8 text-center text-sm text-muted-foreground">Chưa có hoạt động nào được ghi nhận.</p>
        ) : (
          <>
            <ul>
              {items.slice(0, shown).map((item) => {
                const Icon = iconOf(item)
                return (
                  <li key={item.key} className="flex gap-3 border-b py-2.5 last:border-b-0">
                    <span className={cn('mt-1.5 size-2 shrink-0 rounded-full', DOT[item.tone])} aria-hidden />
                    <div className="min-w-0 flex-1">
                      <p className="text-sm">
                        <Icon className="mr-1 inline size-3.5 text-muted-foreground" aria-hidden />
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
                  </li>
                )
              })}
            </ul>
            {items.length > shown && (
              <div className="pt-3 text-center">
                <Button variant="outline" size="sm" onClick={() => setShown((n) => n + PAGE)}>
                  Xem thêm ({items.length - shown})
                </Button>
              </div>
            )}
          </>
        )}
      </CardContent>
    </Card>
  )
}
