import { useMemo, useState } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { VPN_SESSION_STATUS } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { formatDateTime } from '@/shared/utils/format-date'
import { VpnPersonCell } from '../components/vpn-person-cell'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnSessions } from '../hooks/use-vpn'
import type { VpnSession } from '../types/vpn'

/** Mã "tất cả trạng thái" của ô lọc — `0` không phải mã trạng thái nào (bộ mã bắt đầu từ 1). */
const ALL_STATUS = '0'
const ACTIVE_STATUS = 1

function formatDuration(seconds: number | null): string {
  if (seconds == null) return ''
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  return h ? `${h} giờ ${m} phút` : `${m} phút`
}

/** Phiên kết nối VPN — bản gương webvpn, chỉ xem (duoc-CR-805). Ngắt phiên vẫn làm ở webvpn. */
export function VpnSessionListPage() {
  const { title, description } = getVpnSection('sessions')
  const [status, setStatus] = useState(ALL_STATUS)
  const [pageSize, setPageSize] = useState(50)
  const [page, setPage] = usePageResetOnFilterChange([status, pageSize])
  const { data, isLoading, isError, refetch } = useVpnSessions({
    page,
    page_size: pageSize,
    status: Number(status) || undefined,
  })

  const columns = useMemo<DataTableColumn<VpnSession>[]>(
    () => [
      { key: 'person', header: 'Nhân viên', width: 240, hideable: false, cell: (s) => <VpnPersonCell person={s.person} /> },
      { key: 'server', header: 'Máy chủ', width: 140, cell: (s) => s.server_name },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 120,
        cell: (s) => <Badge variant={s.status === ACTIVE_STATUS ? 'default' : 'outline'}>{s.status_label}</Badge>,
      },
      { key: 'connected_at', header: 'Bắt đầu', width: 160, cell: (s) => formatDateTime(s.connected_at) },
      { key: 'disconnected_at', header: 'Kết thúc', width: 160, cell: (s) => formatDateTime(s.disconnected_at) },
      { key: 'duration', header: 'Thời lượng', width: 130, align: 'right', cell: (s) => formatDuration(s.duration_seconds) },
      { key: 'client_ip', header: 'IP truy cập', width: 150, cell: (s) => s.client_ip },
      { key: 'device', header: 'Thiết bị', width: 240, defaultHidden: true, cell: (s) => s.device_name },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader title={title} description={description} />
      <DataTable
        fillHeight
        columns={columns}
        rows={data?.items}
        getRowId={(s) => s.id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage={status === ALL_STATUS ? 'Chưa có phiên kết nối nào.' : 'Không có phiên nào ở trạng thái này.'}
        storageKey="accounting.vpn-sessions"
        toolbar={
          <Select value={status} onValueChange={setStatus}>
            <SelectTrigger className="w-48">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL_STATUS}>Mọi trạng thái</SelectItem>
              {VPN_SESSION_STATUS.map((o) => (
                <SelectItem key={o.value} value={o.value}>
                  {o.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        }
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'phiên',
        }}
      />
    </PageContainer>
  )
}
