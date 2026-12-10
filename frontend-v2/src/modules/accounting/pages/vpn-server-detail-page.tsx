import { AlertTriangle } from 'lucide-react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { PageContainer } from '@/shared/ui/page-container'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { VpnServerDomainsCard } from '../components/vpn-server-domains-card'
import { VpnServerIdentityCard } from '../components/vpn-server-identity-card'
import { VpnServerInfoCard } from '../components/vpn-server-info-card'
import { VpnServerPeopleTab } from '../components/vpn-server-people-tab'
import { VpnServerRowActions } from '../components/vpn-server-row-actions'
import { VpnServerScopeCard } from '../components/vpn-server-scope-card'
import { useVpnServers } from '../hooks/use-vpn'
import { useVpnPeers } from '../hooks/use-vpn-admin'

/**
 * Chi tiết một máy chủ kế toán — theo ĐÚNG trang chi tiết máy chủ của webvpn (anh Được 07/12/2026: "nhấn vào xem chi
 * tiết được luôn, đồng bộ y chang chức năng đó"; lượt hai "làm lại UI"): thẻ danh tính chung `RecordIdentityCard`
 * (tên + chip trạng thái, tên miền chính, địa chỉ:cổng, số người có quyền, số đang kết nối; menu "⋯" Ngừng / Mở lại /
 * Xóa — lượt ba bỏ hai ô số đóng khung vì trông lệch), cảnh báo Mất thiết bị; rồi
 * hai tab (anh Được chốt bố cục chia tab, rồi "tên miền đưa vào thông tin chung"): **Thông tin** (cột trái thẻ
 * Thông tin sửa tại chỗ + Tên miền, cột phải Phạm vi truy cập), **Người có quyền** (bảng rộng, tìm + phân trang tại máy
 * chủ, chế độ Đang kết nối). Tab nằm trên URL.
 *
 * duoc-CR-806 (10/12/2026, "làm lại UI"): đầu trang `DetailPageHeader` (mũi tên về · tên · nút "⋯") và thẻ danh tính
 * `VpnServerIdentityCard` cùng khung với trang chi tiết nhân sự — hết chùm chip; tab Thông tin cột phải cố định 360px.
 * Dữ liệu lấy từ danh sách máy chủ (danh mục nhỏ) nên webhook về là trang tự đổi theo (duoc-CR-805).
 */
export function VpnServerDetailPage() {
  const { serverId } = useParams()
  const navigate = useNavigate()
  const { can } = usePermission()
  const canPeople = can('vpn_access', 'read')
  //  Tab nằm trên URL (`?tab=people`) để dán link mở thẳng đúng tab; giá trị lạ / không có quyền thì về Thông tin.
  const [searchParams, setSearchParams] = useSearchParams()
  const rawTab = searchParams.get('tab')
  const tab = rawTab === 'people' && canPeople ? rawTab : 'info'
  const changeTab = (next: string) =>
    setSearchParams(
      (prev) => {
        const params = new URLSearchParams(prev)
        if (next === 'info') params.delete('tab')
        else params.set('tab', next)
        return params
      },
      { replace: true },
    )
  const { data, isLoading } = useVpnServers()
  const peers = useVpnPeers()
  const server = data?.find((s) => String(s.id) === serverId)

  if (isLoading) {
    return (
      <PageContainer>
        <p className="py-12 text-center text-sm text-muted-foreground">
          Đang tải thông tin máy chủ…
        </p>
      </PageContainer>
    )
  }
  if (!server) {
    return (
      <PageContainer className="space-y-4">
        <DetailPageHeader
          backTo={appRoutes.accounting.vpnServers}
          backLabel="Về Danh sách máy chủ"
          title="Không tìm thấy máy chủ"
        />
        <p className="rounded-md border p-6 text-center text-sm text-destructive">
          Không tìm thấy máy chủ. Máy chủ có thể đã bị xóa.
        </p>
      </PageContainer>
    )
  }

  //  Máy đang trỏ tới một peer không còn trong NetBird: webvpn vẫn báo "Hoạt động" nên phải nói ra ở đây.
  const peer = server.netbird_peer_id
    ? peers.data?.find((p) => p.id === server.netbird_peer_id)
    : undefined
  const peerMissing = Boolean(server.netbird_peer_id && peers.data && !peer)

  return (
    <PageContainer className="space-y-4">
      <DetailPageHeader
        backTo={appRoutes.accounting.vpnServers}
        backLabel="Về Danh sách máy chủ"
        title={server.name}
        primaryActions={
          <VpnServerRowActions
            server={server}
            onDeleted={() => navigate(appRoutes.accounting.vpnServers)}
          />
        }
      />
      <VpnServerIdentityCard server={server} peer={peer} />

      {peerMissing && (
        <div className="flex items-start gap-2 rounded-md border border-destructive/40 bg-destructive/10 p-3 text-sm">
          <AlertTriangle className="mt-0.5 size-4 shrink-0 text-destructive" aria-hidden />
          <div>
            <p className="font-medium text-destructive">Mất thiết bị</p>
            <p className="text-muted-foreground">
              Máy chủ này đang trỏ tới một thiết bị không còn trong mạng. Nhân viên vẫn bấm kết nối
              được nhưng sẽ không tới được máy. Chọn lại ở ô{' '}
              <span className="font-medium">Thiết bị</span> bên dưới rồi bấm{' '}
              <span className="font-medium">Lưu</span>.
            </p>
          </div>
        </div>
      )}

      <Tabs value={tab} onValueChange={changeTab} className="gap-4">
        <TabsList>
          <TabsTrigger value="info">Thông tin</TabsTrigger>
          {canPeople && (
            <TabsTrigger value="people">Người có quyền ({server.allowed_count})</TabsTrigger>
          )}
        </TabsList>
        <TabsContent value="info">
          {/*  Cột phải cố định 360px (cùng trang chi tiết nhân sự): `lg:grid-cols-3` bóp thẻ Phạm vi còn ~310px ở màn
               1280px. `grid-cols-1` + `[&>*]:min-w-0`: thiếu thì ô chọn thiết bị dài kéo cột tràn mép điện thoại. */}
          <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-[minmax(0,1fr)_360px] [&>*]:min-w-0">
            <div className="grid gap-4">
              <VpnServerInfoCard server={server} />
              <VpnServerDomainsCard server={server} />
            </div>
            <VpnServerScopeCard server={server} />
          </div>
        </TabsContent>
        {canPeople && (
          <TabsContent value="people">
            <VpnServerPeopleTab server={server} />
          </TabsContent>
        )}
      </Tabs>
    </PageContainer>
  )
}
