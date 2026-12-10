import { Globe, KeyRound, PlugZap, Server } from 'lucide-react'

import { VPN_ACTIVE_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import type { VpnPeer, VpnServer } from '../types/vpn'
import { VpnIdentityCard } from './vpn-identity-card'

interface VpnServerIdentityCardProps {
  server: VpnServer
  /** Máy MISA (peer NetBird) đang gắn — `undefined` khi chưa gắn hoặc chưa nạp xong danh sách thiết bị. */
  peer: VpnPeer | undefined
}

/** "TuriniPC · online" — tên máy và còn nối mạng hay không; chưa gắn thì rỗng (ô hiện "—"). */
function describePeer(server: VpnServer, peer: VpnPeer | undefined): string {
  if (!server.netbird_peer_id) return ''
  if (!peer) return server.has_peer ? 'Đã liên kết' : ''
  const name = peer.name || peer.hostname || peer.id
  return [name, peer.connected ? 'online' : 'offline'].join(' · ')
}

/**
 * Thẻ danh tính của trang chi tiết máy chủ kế toán (duoc-CR-806, 10/12/2026 — anh Được: "làm lại UI") — cùng khung
 * `VpnIdentityCard` với trang chi tiết nhân sự để hai trang một dáng. Bản trước là `RecordIdentityCard` + một chùm chip
 * (tên miền, địa chỉ, hai chip đếm) — trên điện thoại xếp thành cột chip dài so le cạnh ô biểu tượng.
 *
 * Tên máy chủ KHÔNG nhắc lại — tiêu đề trang đã có. Bốn mục: tên miền chính, địa chỉ:cổng (hai thứ người ta hay chép
 * đi), thiết bị MISA đang gắn, phạm vi truy cập; ba ô số: người có quyền, đang kết nối, số tên miền.
 */
export function VpnServerIdentityCard({ server, peer }: VpnServerIdentityCardProps) {
  const active = server.status === VPN_ACTIVE_STATUS_CODE.ACTIVE
  const primaryDomain = (server.domains.find((d) => d.is_primary) ?? server.domains[0])?.name
  const address = server.port ? `${server.host}:${server.port}` : server.host
  const scopes = server.scopes.map((o) => o.name).join(', ')

  return (
    <VpnIdentityCard
      media={
        <span className="flex size-12 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
          <Server className="size-6" aria-hidden />
        </span>
      }
      badges={<Badge variant={active ? 'default' : 'secondary'}>{server.status_label}</Badge>}
      infoColsClassName="lg:grid-cols-[minmax(0,4fr)_minmax(0,3fr)_minmax(0,3fr)_minmax(0,3fr)]"
      infos={[
        { label: 'Tên miền chính', value: primaryDomain, mono: true },
        { label: 'Địa chỉ', value: address, mono: true },
        { label: 'Thiết bị', value: describePeer(server, peer), copyable: false },
        { label: 'Phạm vi truy cập', value: scopes || 'Chưa phân loại', copyable: false },
      ]}
      stats={[
        { icon: KeyRound, label: 'Có quyền', value: String(server.allowed_count) },
        { icon: PlugZap, label: 'Đang kết nối', value: String(server.active_session_count) },
        { icon: Globe, label: 'Tên miền', value: String(server.domains.length) },
      ]}
    />
  )
}
