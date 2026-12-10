import type { AxiosError } from 'axios'
import { useMemo, useState } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { formatDateTime } from '@/shared/utils/format-date'
import { VpnPeerCard } from '../components/vpn-peer-card'
import { VpnPeerFilters } from '../components/vpn-peer-filters'
import { VpnPeerRowActions } from '../components/vpn-peer-row-actions'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnPeerList } from '../hooks/use-vpn-admin'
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
 * đầy đủ nha"). Dữ liệu là ẢNH CHỤP NetBird trong ERP (`GET /api/vpn/peers`, máy chủ chụp lại mỗi lần nạp nếu gọi
 * được webvpn và mỗi 5 phút). Webvpn tắt thì vẫn hiện lần chụp gần nhất kèm dòng báo, Đổi tên / Xóa khóa lại vì phải đi
 * qua NetBird (anh Được 08/12/2026: dữ liệu đã có ở ERP thì đừng phụ thuộc bên kia, duoc-CR-805).
 */
export function VpnDeviceListPage() {
  const { title } = getVpnSection('devices')
  const { data: list, isLoading, isError, error, refetch } = useVpnPeerList()
  const data = list?.items
  const live = list?.live ?? true
  //  Webvpn không trả lời VÀ chưa chụp lần nào: không có gì để xem, hiện như lỗi để người dùng bấm Làm mới.
  const noSnapshot = Boolean(list && !list.live && list.items.length === 0)
  const [filters, setFilters] = useState(VPN_PEER_DEFAULT_FILTERS)
  const forbidden = (error as AxiosError | null)?.response?.status === 403

  const rows = useMemo(
    () => (data ?? []).filter((p) => matchesVpnPeerFilters(p, filters)),
    [data, filters],
  )
  const osOptions = useMemo(() => collectVpnPeerOptions(data, 'os'), [data])
  const versionOptions = useMemo(() => collectVpnPeerOptions(data, 'version'), [data])

  const columns = useMemo<DataTableColumn<VpnPeer>[]>(
    () => [
      {
        key: 'name',
        header: 'Tên',
        width: 200,
        hideable: false,
        cell: (p) => <span className="font-medium">{p.name ?? '—'}</span>,
      },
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
              {p.user_email && (
                <span className="text-xs text-muted-foreground">{p.user_email}</span>
              )}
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
      {
        key: 'actions',
        header: '',
        width: 56,
        hideable: false,
        cell: (p) => <VpnPeerRowActions peer={p} locked={!live} />,
      },
    ],
    [live],
  )

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title={title}
        //  Khổ hẹp ẩn mô tả (cùng luật `CrudListPage`, duoc-CR-806).
        description={
          <span className="max-md:hidden">
            Thiết bị người dùng đã enroll vào NetBird — trạng thái, chủ sở hữu, lần cuối online.
          </span>
        }
      />
      {forbidden ? (
        <p className="py-12 text-center text-sm text-muted-foreground">
          Danh sách thiết bị dành cho người quản lý. Thiết bị của bạn xem ở trang Tổng quan.
        </p>
      ) : (
        <>
          {list && !live && !noSnapshot && (
            <p className="mb-3 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200">
              Không gọi được webvpn nên đang hiện bản chụp lúc {formatDateTime(list.captured_at)}.
              Trạng thái Online / Offline là lúc chụp; Đổi tên và Xóa thiết bị tạm khóa. Bấm Làm mới
              để thử lại.
            </p>
          )}
          <DataTable
            fillHeight
            idColumn={false}
            columns={columns}
            rows={rows}
            getRowId={(p) => p.id}
            isLoading={isLoading}
            isError={isError || noSnapshot}
            errorMessage="Không đọc được thiết bị từ webvpn và chưa có bản chụp nào. Bấm Làm mới để thử lại."
            onRefresh={() => refetch()}
            emptyMessage={
              (data?.length ?? 0) > 0
                ? 'Không có thiết bị nào khớp bộ lọc.'
                : 'Chưa có thiết bị nào.'
            }
            filtersActive={isVpnPeerFiltered(filters)}
            onResetFilters={() => setFilters(VPN_PEER_DEFAULT_FILTERS)}
            storageKey="accounting.vpn-peers"
            //  Điện thoại: THẺ thay bảng (duoc-CR-806) — xem `VpnPeerCard`.
            mobileCard={(p: VpnPeer) => <VpnPeerCard peer={p} locked={!live} />}
            toolbar={
              <VpnPeerFilters
                value={filters}
                onChange={setFilters}
                osOptions={osOptions}
                versionOptions={versionOptions}
              />
            }
          />
        </>
      )}
    </PageContainer>
  )
}
