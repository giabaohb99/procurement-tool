import type { VpnFilterOption } from '../types/vpn'

/** Giá trị "không lọc" của ô chọn — Select của shadcn không nhận chuỗi rỗng; `0` không phải id nào. */
export const VPN_FILTER_ALL = '0'

/** Lựa chọn máy chủ trả (`{id, name}`) → lựa chọn của ô (`{value, label}`). */
export function toVpnFilterOptions(items: VpnFilterOption[] | undefined) {
  return (items ?? []).map((o) => ({ value: String(o.id), label: o.name }))
}
