import { UserX } from 'lucide-react'

import { Card, CardContent } from '@/shared/ui/card'
import type { VpnOverview } from '../types/vpn'
import { VpnActivityCard } from './vpn-activity-card'
import { VpnAppDownloadCard } from './vpn-app-download-card'
import { VpnPersonAccessCard } from './vpn-person-access-card'
import { VpnPersonNetworkCards } from './vpn-person-network-card'
import { VpnPersonProfileCard } from './vpn-person-profile-card'

interface VpnPersonalOverviewProps {
  data: VpnOverview | undefined
  isLoading: boolean
}

/**
 * Tổng quan của NHÂN VIÊN (máy chủ trả `mode = personal`: mọi quyền đọc VPN chỉ ở phạm vi của mình) — chỉ những gì của
 * chính người đó: hồ sơ, máy chủ được phép, hoạt động gần đây, thiết bị / IP, và cụm tải app. Không có số của cả công ty.
 *
 *   [Hồ sơ]         [Máy chủ của tôi ............]
 *   [Hoạt động ...................] [Tải app     ]
 *                                   [Thiết bị/IP ]
 */
export function VpnPersonalOverview({ data, isLoading }: VpnPersonalOverviewProps) {
  const me = data?.me
  const download = <VpnAppDownloadCard app={data?.app} />

  if (!isLoading && !me) {
    return (
      <div className="grid items-start gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardContent className="flex flex-col items-center gap-2 py-10 text-center text-sm text-muted-foreground">
            <UserX className="size-6" aria-hidden />
            <p className="font-medium text-foreground">Tài khoản của bạn chưa có quyền VPN kế toán.</p>
            <p>Cài ứng dụng ở bên cạnh, rồi báo kế toán trưởng hoặc quản trị để được tạo tài khoản và cấp máy chủ.</p>
          </CardContent>
        </Card>
        {download}
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="grid gap-4 lg:grid-cols-3">
        <VpnPersonProfileCard detail={me ?? undefined} />
        <VpnPersonAccessCard detail={me ?? undefined} personal className="lg:col-span-2" />
      </div>
      <div className="grid items-start gap-4 lg:grid-cols-3">
        <VpnActivityCard
          className="lg:col-span-2"
          sessions={me?.sessions}
          appSessions={me?.app_sessions}
          isLoading={isLoading}
        />
        <div className="space-y-4">
          {download}
          <VpnPersonNetworkCards devices={me?.devices} ips={me?.ips} />
        </div>
      </div>
    </div>
  )
}
