import type { VpnPerson } from '../types/vpn'

interface VpnPersonCellProps {
  person: VpnPerson | null | undefined
}

/**
 * Ô "người" của các bảng VPN: tên + mã NV. Không hiện nhãn khớp / chưa khớp nhân sự ERP (anh Được 08/12/2026: bỏ).
 */
export function VpnPersonCell({ person }: VpnPersonCellProps) {
  if (!person) return <span className="text-muted-foreground">Không rõ</span>
  return (
    <div className="min-w-0">
      <div className="truncate font-medium">{person.full_name || person.email || person.employee_code}</div>
      <div className="truncate text-xs text-muted-foreground">
        {person.employee_code}
      </div>
    </div>
  )
}
