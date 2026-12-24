import { contractTypeLabel } from '../config/contract-type-options'

/** Tên hợp đồng theo nếp đang đặt: `MIA - Hợp đồng mua bán`. Loại *Khác* thì ghi *Hợp đồng* cho đọc xuôi; chưa có mã đối tác thì để trống. */
export function buildContractTitle(partyCode: string, contractType: string): string {
  const code = partyCode.trim()
  if (!code) return ''
  const label = contractType && contractType !== 'other' ? contractTypeLabel(contractType) : 'Hợp đồng'
  return `${code} - ${label}`
}
