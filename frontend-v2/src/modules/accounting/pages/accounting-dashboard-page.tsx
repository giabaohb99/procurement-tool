import { History, KeyRound, Laptop, LogIn, PlugZap, Server } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Card, CardContent, CardHeader, CardTitle } from '@/shared/ui/card'
import { ModuleDashboard } from '@/shared/ui/module-dashboard'
import { StatCard } from '@/shared/ui/stat-card'
import { VpnActivityTimeline } from '../components/vpn-activity-timeline'
import { VpnOverviewActiveCard } from '../components/vpn-overview-active-card'
import { VpnOverviewSyncCard } from '../components/vpn-overview-sync-card'
import { VPN_SECTIONS } from '../config/vpn-sections'
import { useVpnActivity, useVpnOverview } from '../hooks/use-vpn'
import { toVpnActivityItems } from '../utils/vpn-activity'

const RECENT_ACTIVITY = 8

/**
 * Tổng quan phân hệ Kế toán (duoc-CR-805, làm lại 07/12/2026 theo trang chủ webvpn): dải số liệu (máy chủ, người có
 * quyền, đang kết nối, đăng nhập hôm nay, thiết bị), khối Đang kết nối, Đồng bộ webvpn, Hoạt động gần đây, rồi lối vào
 * các màn. Thẻ / khối nào người xem không đọc được khóa tương ứng thì không hiện (máy chủ bỏ hẳn khóa đó).
 */
export function AccountingDashboardPage() {
  const { can } = usePermission()
  const { data, isLoading } = useVpnOverview()
  const canSessions = can('vpn_session', 'read')
  const recent = useVpnActivity({ page: 1, page_size: RECENT_ACTIVITY }, canSessions)
  const sessions = data?.sessions

  const stats = (
    <>
      <div className="mb-4 grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-3 xl:grid-cols-5">
        {can('vpn_server', 'read') && (
          <StatCard icon={Server} label="Máy chủ đang chạy" loading={isLoading} value={data?.servers?.active ?? 0}
            hint={`trên ${data?.servers?.total ?? 0} máy chủ`} to={appRoutes.accounting.vpnServers} />
        )}
        {can('vpn_access', 'read') && (
          <StatCard icon={KeyRound} label="Nhân sự có quyền" loading={isLoading} value={data?.access?.people ?? 0}
            hint={`${data?.access?.grants ?? 0} quyền đang bật`} to={appRoutes.accounting.vpnAccess} />
        )}
        {canSessions && (
          <StatCard icon={PlugZap} label="Đang kết nối" loading={isLoading} value={sessions?.active_count ?? 0}
            hint={`${sessions?.app_online ?? 0} người đang mở ứng dụng`} to={appRoutes.accounting.vpnSessions} />
        )}
        {canSessions && (
          <StatCard icon={LogIn} label="Đăng nhập hôm nay" loading={isLoading} value={sessions?.logins_today ?? 0}
            hint="lượt mở ứng dụng VPN" to={appRoutes.accounting.vpnSessions} />
        )}
        {can('vpn_device', 'read') && (
          <StatCard icon={Laptop} label="Thiết bị" loading={isLoading} value={data?.devices?.total ?? 0}
            hint="máy đã ghi danh VPN" to={appRoutes.accounting.vpnDevices} />
        )}
      </div>

      <div className="grid items-start gap-4 lg:grid-cols-3">
        {canSessions && (
          <div className="space-y-4 lg:col-span-2">
            <VpnOverviewActiveCard sessions={sessions?.active ?? []} total={sessions?.active_count ?? 0}
              isLoading={isLoading} />
            <Card className="gap-0 py-0">
              <CardHeader className="flex flex-row items-center justify-between border-b px-4 py-3 [.border-b]:pb-3">
                <CardTitle className="flex items-center gap-2 text-base">
                  <History className="size-4 text-muted-foreground" aria-hidden />
                  Hoạt động gần đây
                </CardTitle>
                <Link to={appRoutes.accounting.vpnSessions} className="text-sm text-primary hover:underline">
                  Xem tất cả
                </Link>
              </CardHeader>
              <CardContent className="px-4">
                {recent.isLoading ? (
                  <p className="py-8 text-center text-sm text-muted-foreground">Đang tải…</p>
                ) : recent.data?.items.length ? (
                  <VpnActivityTimeline items={toVpnActivityItems(recent.data.items)} />
                ) : (
                  <p className="py-8 text-center text-sm text-muted-foreground">Chưa có hoạt động nào được ghi nhận.</p>
                )}
              </CardContent>
            </Card>
          </div>
        )}
        {data?.sync && data.access && <VpnOverviewSyncCard sync={data.sync} access={data.access} />}
      </div>
    </>
  )

  return (
    <ModuleDashboard
      title="Kế toán"
      description="Phân quyền kết nối tới máy chủ kế toán: ai được nối máy chủ nào, ai đang kết nối, tình trạng đồng bộ webvpn."
      stats={stats}
      shortcuts={VPN_SECTIONS.filter((s) => can(s.entity, 'read')).map((s) => ({
        label: s.title,
        description: s.description,
        path: s.path,
        icon: s.icon,
      }))}
    />
  )
}
