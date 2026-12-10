import { useParams } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { PageContainer } from '@/shared/ui/page-container'
import { VpnActivityCard } from '../components/vpn-activity-card'
import { VpnPersonIdentityCard } from '../components/vpn-person-identity-card'
import { VpnPersonSideCard } from '../components/vpn-person-side-card'
import { useVpnPerson } from '../hooks/use-vpn'

/**
 * Chi tiết một nhân sự trên webvpn — cùng khuôn trang chi tiết máy chủ (anh Được 07/12/2026: *"chỗ này cần bố trí
 * lại"*; thử hai cột rồi một cột dọc đều chê): thẻ danh tính NGANG chung `RecordIdentityCard` ở đầu (tên, mã NV, vai
 * trò, trạng thái, công ty, phòng ban, email, số máy chủ / thiết bị / IP), bên dưới Hoạt động rộng bên trái, cột phải
 * MỘT thẻ gộp Quyền truy cập máy chủ · Thiết bị · Địa chỉ IP (`VpnPersonSideCard`, "chỗ này gom lại được hong"):
 *
 *   [Thẻ danh tính .....................................................]
 *   [Hoạt động — dòng thời gian ...........]  [Quyền truy cập máy chủ]
 *   [                                      ]  [Thiết bị              ]
 *   [                                      ]  [Địa chỉ IP            ]
 *
 * duoc-CR-806 (10/12/2026, "không cân đối" trên điện thoại): thẻ danh tính đổi sang `VpnPersonIdentityCard` (hết chùm
 * chip, bảng nhãn–giá trị có nút chép + dải ba ô số, không nhắc tên lần hai); dưới `lg` cột Quyền / Thiết bị / IP lên
 * TRƯỚC Hoạt động. `grid-cols-1` + `[&>*]:min-w-0`: thiếu thì dòng chữ dài (tên máy NetBird) kéo cột rộng hơn màn và
 * cả hai khối tràn quá mép phải điện thoại.
 *
 * Mở từ ma trận Quyền kết nối. Thẻ hồ sơ dọc (`VpnPersonProfileCard`) vẫn dùng ở Tổng quan riêng của nhân viên.
 */
export function VpnPersonDetailPage() {
  const remoteUserId = Number(useParams().remoteUserId) || 0
  const { data, isLoading, isError } = useVpnPerson(remoteUserId)
  const person = data?.person

  return (
    <PageContainer className="space-y-4">
      <DetailPageHeader
        backTo={appRoutes.accounting.vpnAccess}
        backLabel="Về Quyền kết nối"
        title={person?.full_name ?? (isError ? 'Không tìm thấy nhân sự' : 'Đang tải…')}
      />
      {isError ? (
        <p className="py-12 text-center text-sm text-muted-foreground">
          Không tìm thấy nhân sự này, hoặc người này nằm ngoài phạm vi bạn được xem.
        </p>
      ) : (
        <>
          <VpnPersonIdentityCard detail={data} />
          {/*  Từ `lg` hai cột cao BẰNG NHAU (stretch): Hoạt động ít dòng thì thẻ trái không còn cụt lủn cạnh cột phải dài. */}
          <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[minmax(0,1fr)_360px] lg:items-stretch [&>*]:min-w-0">
            <VpnActivityCard
              sessions={data?.sessions}
              appSessions={data?.app_sessions}
              isLoading={isLoading}
            />
            {/*  Điện thoại: Quyền / Thiết bị / IP lên TRƯỚC Hoạt động — thứ người ta vào trang để xem và gạt, còn dòng thời
                 gian dài thì xuống dưới (duoc-CR-806). Từ `lg` giữ cột phải như cũ. */}
            <div className="max-lg:order-first lg:[&>*]:h-full">
              <VpnPersonSideCard detail={data} />
            </div>
          </div>
        </>
      )}
    </PageContainer>
  )
}
