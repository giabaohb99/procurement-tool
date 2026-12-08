import type { VpnPerson } from '../types/vpn'

interface VpnPersonCellProps {
  person: VpnPerson | null | undefined
}

/**
 * Ô "người" của các bảng VPN: tên + mã NV; người webvpn CHƯA khớp nhân sự ERP thì ghi rõ, để không ai nhầm đó là
 * nhân viên đã có hồ sơ trên ERP.
 */
export function VpnPersonCell({ person }: VpnPersonCellProps) {
  if (!person) return <span className="text-muted-foreground">Không rõ</span>
  return (
    <div className="min-w-0">
      <div className="truncate font-medium">{person.full_name || person.email || person.employee_code}</div>
      <div className="truncate text-xs text-muted-foreground">
        {person.employee_code}
        {!person.matched && <span className="ml-1 text-amber-600 dark:text-amber-400">· chưa khớp nhân sự ERP</span>}
      </div>
    </div>
  )
}
