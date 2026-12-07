import { AlertTriangle, ArrowLeft, Globe, KeyRound, Network, PlugZap, Server } from 'lucide-react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { VPN_ACTIVE_STATUS_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { CopyButton } from '@/shared/ui/copy-button'
import { PageContainer } from '@/shared/ui/page-container'
import { type IdentityChip, RecordIdentityCard } from '@/shared/ui/record-identity-card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { VpnServerDomainsCard } from '../components/vpn-server-domains-card'
import { VpnServerInfoCard } from '../components/vpn-server-info-card'
import { VpnServerPeopleTab } from '../components/vpn-server-people-tab'
import { VpnServerRowActions } from '../components/vpn-server-row-actions'
import { VpnServerScopeCard } from '../components/vpn-server-scope-card'
import { useVpnServers } from '../hooks/use-vpn'
import { useVpnPeers } from '../hooks/use-vpn-admin'

/** Chip địa chỉ CHÉP ĐƯỢC (tên miền, IP:cổng) — người dùng hay cần dán vào MISA / app VPN. */
function CopyChip({
  icon: Icon,
  value,
  label,
}: {
  icon: typeof Globe
  value: string
  label: string
}) {
  return (
    <span className="inline-flex h-6 items-center gap-1 rounded-md border pr-0.5 pl-2 font-mono text-xs">
      <Icon className="size-3 text-muted-foreground" aria-hidden />
      {value}
      <CopyButton value={value} label={label} className="size-5 [&_svg]:size-3" />
    </span>
  )
}

function BackLink() {
  return (
    <Button asChild variant="ghost" size="sm" className="-ml-2 w-fit">
      <Link to={appRoutes.accounting.vpnServers}>
        <ArrowLeft aria-hidden />
        Danh sách máy chủ
      </Link>
    </Button>
  )
}

/**
 * Chi tiết một máy chủ kế toán — theo ĐÚNG trang chi tiết máy chủ của webvpn (anh Được 07/12/2026: "nhấn vào xem chi
 * tiết được luôn, đồng bộ y chang chức năng đó"; lượt hai "làm lại UI"): thẻ danh tính chung `RecordIdentityCard`
 * (tên + chip trạng thái, tên miền chính, địa chỉ:cổng, số người có quyền, số đang kết nối; menu "⋯" Ngừng / Mở lại /
 * Xóa — lượt ba bỏ hai ô số đóng khung vì trông lệch), cảnh báo Mất thiết bị; rồi
 * hai tab (anh Được chốt bố cục chia tab, rồi "tên miền đưa vào thông tin chung"): **Thông tin** (cột trái thẻ
 * Thông tin sửa tại chỗ + Tên miền, cột phải Phạm vi truy cập), **Người có quyền** (bảng rộng, tìm + phân trang tại máy
 * chủ, chế độ Đang kết nối). Tab nằm trên URL. Dữ liệu lấy từ danh sách máy chủ (danh mục nhỏ) nên webhook về là trang tự đổi theo (duoc-CR-805).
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
      <PageContainer className="grid gap-4">
        <BackLink />
        <p className="rounded-md border p-6 text-center text-sm text-destructive">
          Không tìm thấy máy chủ. Máy chủ có thể đã bị xóa.
        </p>
      </PageContainer>
    )
  }

  const active = server.status === VPN_ACTIVE_STATUS_CODE.ACTIVE
  const primaryDomain = (server.domains.find((d) => d.is_primary) ?? server.domains[0])?.name
  const address = server.port ? `${server.host}:${server.port}` : server.host
  //  Thẻ danh tính chung của mọi trang chi tiết: chip trạng thái, rồi tên miền chính + địa chỉ:cổng CHÉP ĐƯỢC, rồi số đếm.
  const statusChip: IdentityChip[] = [{ text: server.status_label, tone: active ? 'ok' : 'muted' }]
  const counts = [
    { icon: KeyRound, text: `${server.allowed_count} người có quyền` },
    { icon: PlugZap, text: `${server.active_session_count} đang kết nối` },
  ]
  //  Máy đang trỏ tới một peer không còn trong NetBird: webvpn vẫn báo "Hoạt động" nên phải nói ra ở đây.
  const peerMissing = Boolean(
    server.netbird_peer_id &&
    peers.data &&
    !peers.data.some((p) => p.id === server.netbird_peer_id),
  )

  return (
    <PageContainer className="grid gap-4">
      <BackLink />
      <RecordIdentityCard
        media={
          <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <Server className="size-5" aria-hidden />
          </span>
        }
        title={server.name}
        chips={statusChip}
        chipsSuffix={
          <>
            {primaryDomain && <CopyChip icon={Globe} value={primaryDomain} label="tên miền" />}
            <CopyChip icon={Network} value={address} label="địa chỉ" />
            {counts.map(({ icon: Icon, text }) => (
              <span
                key={text}
                className="inline-flex h-6 items-center gap-1 rounded-md border px-2 text-xs"
              >
                <Icon className="size-3 text-muted-foreground" aria-hidden />
                {text}
              </span>
            ))}
          </>
        }
        actions={
          <VpnServerRowActions
            server={server}
            onDeleted={() => navigate(appRoutes.accounting.vpnServers)}
          />
        }
      />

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
          <div className="grid items-start gap-4 lg:grid-cols-3">
            <div className="grid gap-4 lg:col-span-2">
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
