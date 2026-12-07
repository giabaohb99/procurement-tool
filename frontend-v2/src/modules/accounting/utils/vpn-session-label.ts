import type { VpnPerson } from '../types/vpn'

/** Nhãn của một phiên trong câu xác nhận Ngắt: "Tên người — Máy chủ"; thiếu người thì chỉ còn máy chủ. */
export function getVpnSessionLabel(person: VpnPerson | null | undefined, serverName: string): string {
  const who = person?.full_name || person?.employee_code
  return who ? `${who} — ${serverName}` : serverName
}
