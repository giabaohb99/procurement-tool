import type { VpnPersonDetail } from '../types/vpn'

type AccessItem = VpnPersonDetail['access'][number]

/** Hiện ô tìm máy chủ khi danh sách dài hơn ngần này dòng. */
export const VPN_ACCESS_SEARCH_THRESHOLD = 6

/**
 * Xếp máy chủ của một người cho thẻ Quyền truy cập: ĐANG kết nối → có quyền → không quyền, trong nhóm xếp theo tên
 * (tiếng Việt). `liveServerNames` = tên máy chủ có phiên đang mở (bản gương ghi tên, không ghi id). Có `search` thì
 * lọc theo tên, không phân biệt hoa thường / dấu cách hai đầu. Không đổi mảng gốc.
 */
export function sortVpnPersonAccess(
  access: AccessItem[],
  liveServerNames: ReadonlySet<string>,
  search = '',
): AccessItem[] {
  const needle = search.trim().toLocaleLowerCase('vi')
  const rank = (a: AccessItem) => (liveServerNames.has(a.server_name) ? 0 : a.allowed ? 1 : 2)
  return access
    .filter((a) => !needle || a.server_name.toLocaleLowerCase('vi').includes(needle))
    .sort(
      (x, y) =>
        rank(x) - rank(y) ||
        x.server_name.localeCompare(y.server_name, 'vi') ||
        x.server_id - y.server_id,
    )
}
