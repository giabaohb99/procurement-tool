import { useParams } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { PageContainer } from '@/shared/ui/page-container'
import { VpnActivityCard } from '../components/vpn-activity-card'
import { VpnPersonAccessCard } from '../components/vpn-person-access-card'
import { VpnPersonNetworkCards } from '../components/vpn-person-network-card'
import { VpnPersonProfileCard } from '../components/vpn-person-profile-card'
import { useVpnPerson } from '../hooks/use-vpn'

/**
 * Chi tiết một nhân sự trên webvpn — bố cục theo trang nhân sự của webvpn (anh Được 07/12/2026: *"bố trí layout lại"*,
 * *"lịch sử kết nối tham khảo UI bên webvpn"*):
 *
 *   [Hồ sơ]        [Quyền truy cập máy chủ ............]
 *   [Hoạt động — dòng thời gian ......] [Thiết bị / IP ]
 *
 * Mở từ ma trận Quyền kết nối. Chỉ xem — bản gương đồng bộ từ webvpn.
 */
export function VpnPersonDetailPage() {
  const remoteUserId = Number(useParams().remoteUserId) || 0
  const { data, isLoading, isError } = useVpnPerson(remoteUserId)

  return (
    <PageContainer className="space-y-4">
      <DetailPageHeader
        backTo={appRoutes.accounting.vpnAccess}
        backLabel="Về Quyền kết nối"
        title={data?.person.full_name ?? (isError ? 'Không tìm thấy nhân sự' : 'Đang tải…')}
      />
      {isError ? (
        <p className="py-12 text-center text-sm text-muted-foreground">
          Không tìm thấy nhân sự này, hoặc người này nằm ngoài phạm vi bạn được xem.
        </p>
      ) : (
        <>
          <div className="grid gap-4 lg:grid-cols-3">
            <VpnPersonProfileCard detail={data} />
            <VpnPersonAccessCard detail={data} className="lg:col-span-2" />
          </div>
          <div className="grid items-start gap-4 lg:grid-cols-3">
            <VpnActivityCard
              className="lg:col-span-2"
              sessions={data?.sessions}
              appSessions={data?.app_sessions}
              isLoading={isLoading}
            />
            <VpnPersonNetworkCards devices={data?.devices} ips={data?.ips} />
          </div>
        </>
      )}
    </PageContainer>
  )
}
