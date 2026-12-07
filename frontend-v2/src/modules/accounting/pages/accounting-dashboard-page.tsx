import { KeyRound, Laptop, LogIn, PlugZap, Server } from 'lucide-react'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { ModuleDashboard } from '@/shared/ui/module-dashboard'
import { StatCard } from '@/shared/ui/stat-card'
import { VpnAccessMonitorCard } from '../components/vpn-access-monitor-card'
import { VpnActivityPanel } from '../components/vpn-activity-panel'
import { VpnAppDownloadCard } from '../components/vpn-app-download-card'
import { VpnPersonalOverview } from '../components/vpn-personal-overview'
import { useVpnOverview } from '../hooks/use-vpn'

//  Khối Hoạt động ở Tổng quan mở 10 dòng / trang (webvpn 15, nhưng ô chọn cỡ trang chung chỉ có 10 · 20 · 50 · 100).
const RECENT_ACTIVITY_PAGE_SIZE = 10

/**
 * Tổng quan phân hệ Kế toán (duoc-CR-805, làm lại 07/12/2026 theo trang chủ webvpn): dải số liệu (máy chủ, người có
 * quyền, đang kết nối, đăng nhập hôm nay, thiết bị), Giám sát truy cập (ai đang nối, ngắt ngay trên dòng), Hoạt động (lọc
 * nhân sự / máy chủ / khoảng ngày + phân trang như webvpn, dùng chung `VpnActivityPanel` với màn Phiên kết nối),
 * ô tải app nằm cuối dải số liệu (anh Được 07/12/2026: "dời cục download lên cụm trên"). Bỏ ô lối tắt cuối trang (menu bên trái đã có đủ) và khối Đồng bộ webvpn (anh Được 07/12/2026). Thẻ / khối nào
 * người xem không đọc được khóa tương ứng thì không hiện (máy chủ bỏ hẳn khóa đó).
 *
 * Nhân viên chỉ có phạm vi của mình (máy chủ trả `mode = personal`) thấy bản riêng `VpnPersonalOverview`: chỉ tài khoản
 * của chính họ + cụm tải app, không có số của cả công ty, không có lối vào các màn quản trị. Cả hai bản đều có cụm tải
 * app nhân viên (anh Được 07/12/2026).
 */
export function AccountingDashboardPage() {
  const { can } = usePermission()
  const { data, isLoading, isFetching, refetch } = useVpnOverview()
  const canSessions = can('vpn_session', 'read')
  const personal = data?.mode === 'personal'
  const sessions = data?.sessions

  //  Chưa biết chế độ thì chưa dựng gì — tránh nhá thẻ số liệu quản trị trước mặt nhân viên rồi mới đổi.
  const stats = isLoading ? (
    <p className="py-12 text-center text-sm text-muted-foreground">Đang tải…</p>
  ) : personal ? (
    <VpnPersonalOverview data={data} isLoading={isLoading} />
  ) : (
    <>
      <div className="mb-4 grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-3 xl:grid-cols-6">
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
        <VpnAppDownloadCard app={data?.app} compact />
      </div>

      {canSessions && (
        <div className="space-y-4">
          <VpnAccessMonitorCard sessions={sessions?.active ?? []} total={sessions?.active_count ?? 0}
            isLoading={isLoading} isFetching={isFetching} onRefresh={() => refetch()} />
          <VpnActivityPanel defaultPageSize={RECENT_ACTIVITY_PAGE_SIZE} />
        </div>
      )}
    </>
  )

  return (
    <ModuleDashboard
      title="Kế toán"
      description={
        personal
          ? 'Kết nối VPN của bạn tới máy chủ kế toán: máy chủ được phép, lịch sử kết nối, thiết bị, và ứng dụng để cài.'
          : 'Phân quyền kết nối tới máy chủ kế toán: ai được nối máy chủ nào, ai đang kết nối, lịch sử truy cập.'
      }
      stats={stats}
    />
  )
}
