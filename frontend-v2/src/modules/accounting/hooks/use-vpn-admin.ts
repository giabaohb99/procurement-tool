import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useMemo } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { queryKeys } from '@/shared/constants/query-keys'
import {
  addVpnServerDomain,
  blockVpnIp,
  createVpnAccount,
  createVpnServer,
  deleteVpnPeer,
  deleteVpnServer,
  fetchVpnAccountCandidates,
  fetchVpnBlockedIps,
  fetchVpnOrgs,
  fetchVpnPeers,
  killVpnSession,
  removeVpnServerDomain,
  renameVpnPeer,
  setVpnServerPrimaryDomain,
  unblockVpnIp,
  updateVpnServer,
} from '../api/vpn-admin-api'
import type { VpnServerUpdateBody } from '../types/vpn'
import { normalizeVpnIp } from '../utils/vpn-ip'
import { invalidateVpnMirror } from './invalidate-vpn-mirror'
import { useVpnSyncMode } from './use-vpn'

export const VPN_ONE_WAY_HINT = 'Đang đồng bộ một chiều (webvpn → ERP)'

/**
 * Cổng của một nút thao tác: `visible` = có quyền (không có thì đừng vẽ nút), `disabled` = có quyền nhưng đang đồng bộ
 * MỘT chiều, `hint` = câu giải thích khi khóa. Chưa nạp xong chế độ đồng bộ thì cũng khóa — khỏi bấm vào một lệnh 409.
 */
export function useVpnActionGate(entity: PermissionEntity, action: PermissionAction) {
  const { can } = usePermission()
  const { data: mode } = useVpnSyncMode()
  const twoWay = Boolean(mode?.two_way)
  return { visible: can(entity, action), disabled: !twoWay, hint: mode && !twoWay ? VPN_ONE_WAY_HINT : undefined }
}

export function useVpnBlockedIps(enabled = true) {
  return useQuery({ queryKey: queryKeys.accounting.vpnBlockedIps(), queryFn: fetchVpnBlockedIps, enabled })
}

/**
 * Tập IP đang bị chặn (đã chuẩn hóa) để đối chiếu từng dòng Hoạt động. Chỉ người được chặn / bỏ chặn (`vpn_session.write`)
 * mới nạp — nhân viên thường không tải danh sách IP bị chặn của cả công ty.
 */
export function useVpnBlockedIpSet(enabled: boolean): ReadonlySet<string> {
  const { can } = usePermission()
  const { data } = useVpnBlockedIps(enabled && can('vpn_session', 'write'))
  return useMemo(() => new Set((data ?? []).map((b) => normalizeVpnIp(b.ip))), [data])
}

/** Nhân sự ERP để chọn cấp tài khoản VPN — chỉ nạp khi mở hộp (danh sách cả công ty). */
export function useVpnAccountCandidates(enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnAccountCandidates(),
    queryFn: fetchVpnAccountCandidates,
    enabled,
  })
}

export function useVpnOrgs(enabled = true) {
  return useQuery({ queryKey: queryKeys.accounting.vpnOrgs(), queryFn: fetchVpnOrgs, enabled, staleTime: 60_000 })
}

/** Màn Thiết bị: ảnh chụp NetBird trong ERP kèm cờ `live` (mỗi lần nạp, máy chủ chụp lại nếu gọi được webvpn). */
export function useVpnPeerList(enabled = true) {
  return useQuery({ queryKey: queryKeys.accounting.vpnPeers(), queryFn: fetchVpnPeers, enabled, staleTime: 10_000 })
}

/** Chỉ danh sách thiết bị (ô chọn thiết bị của máy chủ) — cùng khóa truy vấn với `useVpnPeerList`. */
export function useVpnPeers(enabled = true) {
  return useQuery({
    queryKey: queryKeys.accounting.vpnPeers(),
    queryFn: fetchVpnPeers,
    enabled,
    staleTime: 10_000,
    select: (list) => list.items,
  })
}

/** Khuôn chung: gọi lệnh, thành công thì nạp lại bản gương hai lượt. Lỗi đã có `httpClient` tự toast. */
function useVpnCommand<TVars>(mutationFn: (vars: TVars) => Promise<unknown>) {
  const queryClient = useQueryClient()
  return useMutation({ mutationFn, onSuccess: () => invalidateVpnMirror(queryClient) })
}

export const useKillVpnSession = () => useVpnCommand(killVpnSession)
export const useBlockVpnIp = () => useVpnCommand(blockVpnIp)
export const useUnblockVpnIp = () => useVpnCommand(unblockVpnIp)
export const useCreateVpnServer = () => useVpnCommand(createVpnServer)
export const useCreateVpnAccount = () => useVpnCommand(createVpnAccount)
export const useDeleteVpnServer = () => useVpnCommand(deleteVpnServer)

export const useUpdateVpnServer = () =>
  useVpnCommand(({ id, body }: { id: number; body: VpnServerUpdateBody }) => updateVpnServer(id, body))

export const useAddVpnServerDomain = () =>
  useVpnCommand(({ serverId, label }: { serverId: number; label: string }) => addVpnServerDomain(serverId, label))

export const useSetVpnServerPrimaryDomain = () =>
  useVpnCommand(({ serverId, domainId }: { serverId: number; domainId: number }) =>
    setVpnServerPrimaryDomain(serverId, domainId),
  )

export const useRemoveVpnServerDomain = () =>
  useVpnCommand(({ serverId, domainId }: { serverId: number; domainId: number }) =>
    removeVpnServerDomain(serverId, domainId),
  )

export const useRenameVpnPeer = () =>
  useVpnCommand(({ peerId, name }: { peerId: string; name: string }) => renameVpnPeer(peerId, name))

export const useDeleteVpnPeer = () =>
  useVpnCommand(({ peerId, name }: { peerId: string; name: string }) => deleteVpnPeer(peerId, name))
