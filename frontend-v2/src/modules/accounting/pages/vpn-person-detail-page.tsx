import { Building2, Globe, IdCard, Laptop, Mail, Server, Users } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { useParams } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { PageContainer } from '@/shared/ui/page-container'
import { type IdentityChip, RecordIdentityCard } from '@/shared/ui/record-identity-card'
import { VpnActivityCard } from '../components/vpn-activity-card'
import { VpnCopyChip } from '../components/vpn-copy-chip'
import { VpnPersonSideCard } from '../components/vpn-person-side-card'
import { useVpnPerson } from '../hooks/use-vpn'
import { getInitials } from '../utils/vpn-format'

/** Chip số đếm trên thẻ danh tính (máy chủ được phép, thiết bị, IP) — cùng dáng chip của trang chi tiết máy chủ. */
function InfoChip({ icon: Icon, text }: { icon: LucideIcon; text: string }) {
  return (
    <span className="inline-flex h-6 max-w-full items-center gap-1 rounded-md border px-2 text-xs">
      <Icon className="size-3 shrink-0 text-muted-foreground" aria-hidden />
      <span className="truncate">{text}</span>
    </span>
  )
}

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
 * Mở từ ma trận Quyền kết nối. Thẻ hồ sơ dọc (`VpnPersonProfileCard`) vẫn dùng ở Tổng quan riêng của nhân viên.
 */
export function VpnPersonDetailPage() {
  const remoteUserId = Number(useParams().remoteUserId) || 0
  const { data, isLoading, isError } = useVpnPerson(remoteUserId)
  const person = data?.person

  const chips: IdentityChip[] = [
    ...(data?.remote_role_label ? [{ text: data.remote_role_label }] : []),
    ...(person?.remote_status_label
      ? [{ text: person.remote_status_label, tone: 'ok' as const }]
      : []),
  ]
  //  Chip CHÉP ĐƯỢC (anh Được 07/12/2026: "có chức năng copy nữa nha") — bỏ qua giá trị trống.
  const copyables = [
    { icon: IdCard, value: person?.employee_code, label: 'mã NV', mono: true },
    { icon: Building2, value: person?.company_name, label: 'công ty' },
    { icon: Users, value: person?.department_name, label: 'phòng ban' },
    { icon: Mail, value: person?.email, label: 'email' },
  ].filter((c): c is { icon: LucideIcon; value: string; label: string; mono?: boolean } =>
    Boolean(c.value),
  )
  const counts = [
    {
      icon: Server,
      text: `${data?.access.filter((a) => a.allowed).length ?? 0} máy chủ được phép`,
    },
    { icon: Laptop, text: `${data?.devices?.length ?? 0} thiết bị` },
    { icon: Globe, text: `${data?.ips?.length ?? 0} IP` },
  ]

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
          <RecordIdentityCard
            media={
              <span className="flex size-12 shrink-0 items-center justify-center rounded-full bg-primary/10 text-base font-semibold text-primary">
                {getInitials(person?.full_name ?? '')}
              </span>
            }
            title={person?.full_name ?? '…'}
            chips={chips}
            chipsSuffix={
              <>
                {person && !person.matched && (
                  <Badge variant="outline" className="text-amber-700 dark:text-amber-400">
                    Chưa khớp nhân sự ERP
                  </Badge>
                )}
                {copyables.map((c) => (
                  <VpnCopyChip
                    key={c.label}
                    icon={c.icon}
                    value={c.value}
                    label={c.label}
                    mono={c.mono}
                  />
                ))}
                {data && counts.map((c) => <InfoChip key={c.text} icon={c.icon} text={c.text} />)}
              </>
            }
          />
          <div className="grid items-start gap-4 lg:grid-cols-3">
            <VpnActivityCard
              className="lg:col-span-2"
              sessions={data?.sessions}
              appSessions={data?.app_sessions}
              isLoading={isLoading}
            />
            <VpnPersonSideCard detail={data} />
          </div>
        </>
      )}
    </PageContainer>
  )
}
