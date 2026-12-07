import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { VpnActivityPanel } from '../components/vpn-activity-panel'
import { getVpnSection } from '../config/vpn-sections'

/**
 * Phiên kết nối — dòng thời gian Hoạt động của MỌI người trong phạm vi được xem, khuôn y trang Hoạt động của webvpn
 * (anh Được 07/12/2026). Khối lọc + dòng thời gian + phân trang nằm ở `VpnActivityPanel`, dùng chung với trang Tổng
 * quan (duoc-CR-805).
 */
export function VpnActivityPage() {
  const { title, description } = getVpnSection('sessions')
  return (
    <PageContainer>
      <PageHeader title={title} description={description} />
      <VpnActivityPanel />
    </PageContainer>
  )
}
