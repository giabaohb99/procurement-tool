import { Badge } from '@/shared/ui/badge'
import { Card, CardContent } from '@/shared/ui/card'
import type { VpnPersonDetail } from '../types/vpn'
import { getInitials } from '../utils/vpn-format'

interface VpnPersonProfileCardProps {
  detail: VpnPersonDetail | undefined
  className?: string
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between gap-3 border-b py-2 text-sm last:border-b-0">
      <span className="text-muted-foreground">{label}</span>
      <span className="text-right font-medium break-all">{value || '—'}</span>
    </div>
  )
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg bg-muted/50 px-2 py-2 text-center">
      <div className="text-lg font-semibold tabular-nums">{value}</div>
      <div className="text-xs text-muted-foreground">{label}</div>
    </div>
  )
}

/** Thẻ hồ sơ của trang chi tiết nhân sự VPN — bám thẻ hồ sơ của webvpn: vòng tên lớn, thông tin, ba số tóm tắt. */
export function VpnPersonProfileCard({ detail, className }: VpnPersonProfileCardProps) {
  const person = detail?.person
  return (
    <Card className={className}>
      <CardContent className="space-y-4">
        <div className="flex flex-col items-center gap-2 text-center">
          <span className="flex size-16 items-center justify-center rounded-full bg-primary/10 text-xl font-semibold text-primary">
            {getInitials(person?.full_name ?? '')}
          </span>
          <div>
            <div className="text-base font-semibold">{person?.full_name ?? '…'}</div>
            <div className="text-sm text-muted-foreground">{person?.employee_code}</div>
          </div>
          <div className="flex flex-wrap justify-center gap-1">
            {detail?.remote_role_label && <Badge variant="secondary">{detail.remote_role_label}</Badge>}
            {person?.remote_status_label && <Badge variant="outline">{person.remote_status_label}</Badge>}
            {person && !person.matched && (
              <Badge variant="outline" className="text-amber-700 dark:text-amber-400">
                Chưa khớp nhân sự ERP
              </Badge>
            )}
          </div>
        </div>
        <div className="grid grid-cols-3 gap-2">
          <Stat label="Máy chủ" value={detail?.access.filter((a) => a.allowed).length ?? 0} />
          <Stat label="Thiết bị" value={detail?.devices?.length ?? 0} />
          <Stat label="IP" value={detail?.ips?.length ?? 0} />
        </div>
        <div>
          <InfoRow label="Email" value={person?.email ?? ''} />
          <InfoRow label="Công ty" value={person?.company_name ?? ''} />
          <InfoRow label="Phòng ban" value={person?.department_name ?? ''} />
        </div>
      </CardContent>
    </Card>
  )
}
