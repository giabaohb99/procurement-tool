import type { AxiosError } from 'axios'
import { useMemo, useState } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { formatDateTime } from '@/shared/utils/format-date'
import { VpnPeerFilters } from '../components/vpn-peer-filters'
import { VpnPeerRowActions } from '../components/vpn-peer-row-actions'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnPeers } from '../hooks/use-vpn-admin'
import type { VpnPeer } from '../types/vpn'
import {
  VPN_PEER_DEFAULT_FILTERS,
  collectVpnPeerOptions,
  isVpnPeerFiltered,
  matchesVpnPeerFilters,
} from '../utils/vpn-peer-filter'

/**
 * Thiết bị — theo ĐÚNG trang Thiết bị của webvpn (anh Được 07/12/2026: "follow theo UI như webvpn"): ô tìm tên / tên
 * máy / IP, ô lọc Thiết bị · Máy chủ · Tất cả (mặc định Thiết bị), cột Tên · Loại · Người dùng · IP · Trạng thái · OS ·
 * Version · Last seen, menu "⋯" Đổi tên / Xóa thiết bị. Thêm lọc Trạng thái · OS · Version (anh Được: "có các bộ lọc
 * đầy đủ nha"). Dữ liệu đọc SỐNG từ NetBird qua webvpn (`GET /api/vpn/peers`),
 * không phải bản gương, nên trạng thái Online / Offline là thật (duoc-CR-805).
 */
export function VpnDeviceListPage() {
  const { title } = getVpnSection('devices')
  const { data, isLoading, isError, error, refetch } = useVpnPeers()
  const [filters, setFilters] = useState(VPN_PEER_DEFAULT_FILTERS)
  const forbidden = (error as AxiosError | null)?.response?.status === 403

  const rows = useMemo(() => (data ?? []).filter((p) => matchesVpnPeerFilters(p, filters)), [data, filters])
  const osOptions = useMemo(() => collectVpnPeerOptions(data, 'os'), [data])
  const versionOptions = useMemo(() => collectVpnPeerOptions(data, 'version'), [data])

  const columns = useMemo<DataTableColumn<VpnPeer>[]>(
    () => [
      { key: 'name', header: 'Tên', width: 200, hideable: false, cell: (p) => <span className="font-medium">{p.name ?? '—'}</span> },
      {
        key: 'kind',
        header: 'Loại',
        width: 100,
        cell: (p) => (
          <Badge variant="secondary" className="font-normal">
            {p.is_server ? 'Máy chủ' : 'Thiết bị'}
          </Badge>
        ),
      },
      {
        key: 'user',
        header: 'Người dùng',
        width: 170,
        cell: (p) =>
          p.user_name || p.user_email ? (
            <div className="flex flex-col">
              <span>{p.user_name ?? '—'}</span>
              {p.user_email && <span className="text-xs text-muted-foreground">{p.user_email}</span>}
            </div>
          ) : (
            <span className="text-muted-foreground">—</span>
          ),
      },
      { key: 'ip', header: 'IP', width: 130, cell: (p) => p.ip ?? '—' },
      {
        key: 'connected',
        header: 'Trạng thái',
        width: 110,
        cell: (p) =>
          p.connected ? (
            <Badge className="bg-emerald-600 text-white hover:bg-emerald-600">Online</Badge>
          ) : (
            <Badge variant="secondary">Offline</Badge>
          ),
      },
      { key: 'os', header: 'OS', width: 120, cell: (p) => p.os ?? '—' },
      { key: 'version', header: 'Version', width: 90, cell: (p) => p.version ?? '—' },
      {
        key: 'last_seen',
        header: 'Last seen',
        width: 150,
        cell: (p) => <span className="text-muted-foreground">{formatDateTime(p.last_seen)}</span>,
      },
      { key: 'actions', header: '', width: 56, hideable: false, cell: (p) => <VpnPeerRowActions peer={p} /> },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader title={title} description="Thiết bị người dùng đã enroll vào NetBird — trạng thái, chủ sở hữu, lần cuối online." />
      {forbidden ? (
        <p className="py-12 text-center text-sm text-muted-foreground">
          Danh sách thiết bị dành cho người quản lý. Thiết bị của bạn xem ở trang Tổng quan.
        </p>
      ) : (
        <DataTable
          fillHeight
          idColumn={false}
          columns={columns}
          rows={rows}
          getRowId={(p) => p.id}
          isLoading={isLoading}
          isError={isError}
          errorMessage="Không đọc được thiết bị từ webvpn. Bấm Làm mới để thử lại."
          onRefresh={() => refetch()}
          emptyMessage={(data?.length ?? 0) > 0 ? 'Không có thiết bị nào khớp bộ lọc.' : 'Chưa có thiết bị nào.'}
          filtersActive={isVpnPeerFiltered(filters)}
          onResetFilters={() => setFilters(VPN_PEER_DEFAULT_FILTERS)}
          storageKey="accounting.vpn-peers"
          toolbar={
            <VpnPeerFilters
              value={filters}
              onChange={setFilters}
              osOptions={osOptions}
              versionOptions={versionOptions}
            />
          }
        />
      )}
    </PageContainer>
  )
}
