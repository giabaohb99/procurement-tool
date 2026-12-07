import { History } from 'lucide-react'
import { useMemo, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import type { VpnPersonAppSession, VpnPersonSession } from '../types/vpn'
import { buildVpnActivity } from '../utils/vpn-activity'
import { VpnActivityTimeline } from './vpn-activity-timeline'
import { VpnKillActivityAction } from './vpn-kill-session-button'

const PAGE = 15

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
            <VpnActivityTimeline
              items={items.slice(0, shown)}
              renderAction={(item) => <VpnKillActivityAction item={item} />}
            />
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
