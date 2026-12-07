import type { QueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'

/** Webvpn báo về qua webhook sau vài giây — nạp lại lượt hai sau chừng ấy để bản gương kịp đổi. */
export const VPN_MIRROR_REFRESH_DELAY_MS = 2500

/** Nạp lại mọi khóa bản gương VPN NGAY và thêm một lượt sau `VPN_MIRROR_REFRESH_DELAY_MS`. */
export function invalidateVpnMirror(queryClient: QueryClient) {
  const refresh = () => void queryClient.invalidateQueries({ queryKey: queryKeys.accounting.vpnAll() })
  refresh()
  setTimeout(refresh, VPN_MIRROR_REFRESH_DELAY_MS)
}
