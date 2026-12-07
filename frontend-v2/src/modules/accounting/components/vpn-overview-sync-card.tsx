import { ArrowLeftRight, ArrowRight, TriangleAlert } from 'lucide-react'
import type { ReactNode } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { formatDateTime, formatRelativeTime } from '@/shared/utils/format-date'
import type { VpnOverview } from '../types/vpn'

interface VpnOverviewSyncCardProps {
  sync: NonNullable<VpnOverview['sync']>
  access: NonNullable<VpnOverview['access']>
}

function Row({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-3 border-b py-2.5 text-sm last:border-b-0">
      <span className="text-muted-foreground">{label}</span>
      <span className="text-right">{children}</span>
    </div>
  )
}

/**
 * Khối "Đồng bộ webvpn" của trang Tổng quan: chế độ đang chạy, lần cuối nhận thay đổi từ webvpn, và số ô quyền đã sửa
 * trên ERP mà chưa sang (chờ gửi) hoặc bị webvpn từ chối — hai số này khác 0 là có việc cần xem.
 */
export function VpnOverviewSyncCard({ sync, access }: VpnOverviewSyncCardProps) {
  const ModeIcon = sync.two_way ? ArrowLeftRight : ArrowRight
  return (
    <Card className="gap-0 py-0">
      <CardHeader className="border-b px-4 py-3 [.border-b]:pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <ModeIcon className="size-4 text-muted-foreground" aria-hidden />
          Đồng bộ webvpn
        </CardTitle>
      </CardHeader>
      <CardContent className="px-4 pb-1">
        <Row label="Chế độ">
          {!sync.enabled ? (
            <Badge variant="outline">Đang tắt</Badge>
          ) : sync.two_way ? (
            <Badge>Hai chiều</Badge>
          ) : (
            <Badge variant="secondary">Một chiều (webvpn → ERP)</Badge>
          )}
        </Row>
        <Row label="Nhận lần cuối">
          {sync.last_received_at ? (
            <span title={formatDateTime(sync.last_received_at)}>{formatRelativeTime(sync.last_received_at)}</span>
          ) : (
            <span className="text-muted-foreground">Chưa nhận lần nào</span>
          )}
        </Row>
        <Row label="Chờ gửi sang webvpn">
          <span className={cn(access.pending > 0 && 'font-medium text-amber-600 dark:text-amber-400')}>
            {access.pending}
          </span>
        </Row>
        <Row label="Webvpn từ chối">
          {access.rejected > 0 ? (
            <span className="inline-flex items-center gap-1 font-medium text-destructive">
              <TriangleAlert className="size-3.5" aria-hidden />
              {access.rejected}
            </span>
          ) : (
            0
          )}
        </Row>
      </CardContent>
    </Card>
  )
}
