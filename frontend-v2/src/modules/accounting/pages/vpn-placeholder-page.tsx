import { Construction } from 'lucide-react'

import { Card, CardContent } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { getVpnSection, type VpnSectionKey } from '../config/vpn-sections'

interface VpnPlaceholderPageProps {
  section: VpnSectionKey
}

/**
 * Trang trống của đợt vỏ (duoc-CR-805, P1) — dùng chung cho bốn mục Phân quyền kết
 * nối. P4 thay từng mục bằng màn thật rồi xóa tệp này.
 *
 * Nói rõ chỗ đang làm thật để không ai tưởng màn ERP đã có hiệu lực: app kết nối
 * của nhân viên vẫn gọi backend dego-ketoan cho tới khi xong phần đồng bộ (P5).
 */
export function VpnPlaceholderPage({ section }: VpnPlaceholderPageProps) {
  const { title, description } = getVpnSection(section)

  return (
    <PageContainer>
      <PageHeader title={title} description={description} />
      <Card>
        <CardContent className="flex flex-col items-center gap-3 py-12 text-center">
          <Construction className="size-10 text-muted-foreground" aria-hidden />
          <p className="font-medium">Màn này đang được dựng</p>
          <p className="max-w-md text-sm text-muted-foreground">
            Việc cấp quyền kết nối hiện vẫn làm ở trang quản trị VPN cũ (webvpn.degoholding.vn).
            Màn ở đây sẽ thay thế khi phần dữ liệu và đồng bộ hoàn tất.
          </p>
        </CardContent>
      </Card>
    </PageContainer>
  )
}
