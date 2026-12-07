import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import {
  fetchVpnAccessMatrix,
  fetchVpnDevices,
  fetchVpnPerson,
  fetchVpnServers,
  fetchVpnSessions,
  type VpnAccessMatrixParams,
} from '../api/vpn-api'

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

export function useVpnSessions(params: { page: number; page_size: number; status?: number }) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnSessions({ ...params }),
    queryFn: () => fetchVpnSessions(params),
    placeholderData: keepPreviousData,
  })
}

export function useVpnPerson(remoteUserId: number) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnPerson(remoteUserId),
    queryFn: () => fetchVpnPerson(remoteUserId),
    enabled: remoteUserId > 0,
  })
}
