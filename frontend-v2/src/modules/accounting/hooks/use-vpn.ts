import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import {
  fetchVpnAccessMatrix,
  fetchVpnActivity,
  fetchVpnDevices,
  fetchVpnOverview,
  fetchVpnPerson,
  fetchVpnServers,
  fetchVpnSyncMode,
  putVpnAccess,
  type VpnAccessMatrixParams,
  type VpnActivityParams,
} from '../api/vpn-api'
import { invalidateVpnMirror } from './invalidate-vpn-mirror'

/** Hook đọc bản gương VPN (duoc-CR-805). Danh sách phân trang giữ trang cũ trong lúc nạp trang mới. */

export function useVpnServers() {
  return useQuery({ queryKey: queryKeys.accounting.vpnServers(), queryFn: fetchVpnServers })
}

export function useVpnAccessMatrix(params: VpnAccessMatrixParams) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnAccessMatrix({ ...params }),
    queryFn: () => fetchVpnAccessMatrix(params),
    placeholderData: keepPreviousData,
  })
}

export function useVpnDevices(params: { page: number; page_size: number }) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnDevices({ ...params }),
    queryFn: () => fetchVpnDevices(params),
    placeholderData: keepPreviousData,
  })
}

/** `enabled = false` khi khoảng ngày ngược — khỏi gọi một lượt chắc chắn 422. */
export function useVpnActivity(params: VpnActivityParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnActivity({ ...params }),
    queryFn: () => fetchVpnActivity(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useVpnPerson(remoteUserId: number) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnPerson(remoteUserId),
    queryFn: () => fetchVpnPerson(remoteUserId),
    enabled: remoteUserId > 0,
  })
}

/**
 * Gạt công tắc quyền kết nối. Xong thì nạp lại mọi khóa VPN (ma trận, chi tiết người, số đếm máy chủ) ngay và thêm
 * một lượt sau vài giây — webvpn báo bản gương về qua webhook.
 */
export function useSetVpnAccess() {
  const queryClient = useQueryClient()
  return useMutation({ mutationFn: putVpnAccess, onSuccess: () => invalidateVpnMirror(queryClient) })
}

export function useVpnSyncMode() {
  return useQuery({ queryKey: queryKeys.accounting.vpnSyncMode(), queryFn: fetchVpnSyncMode, staleTime: 60_000 })
}

/** Tổng quan tự làm mới mỗi 30 giây: số "đang kết nối" là thứ người ta mở trang này để xem. */
export function useVpnOverview() {
  return useQuery({
    queryKey: queryKeys.accounting.vpnOverview(),
    queryFn: fetchVpnOverview,
    refetchInterval: 30_000,
  })
}
