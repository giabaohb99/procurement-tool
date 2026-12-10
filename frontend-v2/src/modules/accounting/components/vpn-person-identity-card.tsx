import { Globe, Laptop, Server } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import type { VpnPersonDetail } from '../types/vpn'
import { getInitials } from '../utils/vpn-format'
import { VpnIdentityCard } from './vpn-identity-card'

interface VpnPersonIdentityCardProps {
  detail: VpnPersonDetail | undefined
}

/**
 * Thẻ danh tính của trang chi tiết nhân sự VPN (duoc-CR-806, 10/12/2026 — anh Được: "hiện nó không cân đối") — khung
 * chung `VpnIdentityCard`. Tên người KHÔNG nhắc lại — tiêu đề trang đã có.
 *
 * Bốn cột thông tin KHÔNG chia đều ở `lg`: Email và Công ty dài, Mã NV và Phòng ban ngắn — chia đều thì ở màn 1280px cả
 * email lẫn tên công ty bị cắt "…".
 */
export function VpnPersonIdentityCard({ detail }: VpnPersonIdentityCardProps) {
  const person = detail?.person
  const allowed = detail?.access.filter((a) => a.allowed).length ?? 0
  const deviceCount = (detail?.login_devices ?? detail?.devices)?.length ?? 0

  return (
    <VpnIdentityCard
      media={
        <span className="flex size-12 shrink-0 items-center justify-center rounded-full bg-primary/10 text-base font-semibold text-primary">
          {getInitials(person?.full_name ?? '')}
        </span>
      }
      badges={
        <>
          {detail?.remote_role_label && (
            <Badge variant="secondary">{detail.remote_role_label}</Badge>
          )}
          {person?.remote_status_label && <Badge>{person.remote_status_label}</Badge>}
        </>
      }
      infoColsClassName="lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)_minmax(0,4fr)_minmax(0,2fr)]"
      infos={[
        { label: 'Mã NV', value: person?.employee_code, mono: true },
        { label: 'Email', value: person?.email },
        { label: 'Công ty', value: person?.company_name },
        { label: 'Phòng ban', value: person?.department_name },
      ]}
      stats={[
        { icon: Server, label: 'Máy chủ', value: `${allowed}/${detail?.access.length ?? 0}` },
        { icon: Laptop, label: 'Thiết bị', value: String(deviceCount) },
        { icon: Globe, label: 'IP', value: String(detail?.ips?.length ?? 0) },
      ]}
    />
  )
}
