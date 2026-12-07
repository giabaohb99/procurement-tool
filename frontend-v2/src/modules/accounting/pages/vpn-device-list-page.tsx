import { useMemo, useState } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { formatDateTime } from '@/shared/utils/format-date'
import { VpnPersonCell } from '../components/vpn-person-cell'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnDevices } from '../hooks/use-vpn'
import type { VpnDevice } from '../types/vpn'

/** Thiết bị VPN — máy của nhân viên đã ghi danh NetBird, bản gương webvpn, chỉ xem (duoc-CR-805). */
export function VpnDeviceListPage() {
  const { title, description } = getVpnSection('devices')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(50)
  const { data, isLoading, isError, refetch } = useVpnDevices({ page, page_size: pageSize })

  const columns = useMemo<DataTableColumn<VpnDevice>[]>(
    () => [
      { key: 'person', header: 'Nhân viên', width: 240, hideable: false, cell: (d) => <VpnPersonCell person={d.person} /> },
      { key: 'company', header: 'Pháp nhân', width: 220, wrap: true, cell: (d) => d.person?.company_name ?? '' },
      { key: 'device_name', header: 'Tên máy', width: 260, cell: (d) => d.device_name },
      { key: 'virtual_ip', header: 'IP ảo', width: 140, cell: (d) => d.virtual_ip },
      { key: 'last_seen', header: 'Thấy lần cuối', width: 160, cell: (d) => formatDateTime(d.last_seen) },
      { key: 'peer', header: 'Mã peer NetBird', width: 200, defaultHidden: true, cell: (d) => d.netbird_peer_id },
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
        getRowId={(d) => d.id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage="Chưa có thiết bị nào."
        storageKey="accounting.vpn-devices"
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: (size) => {
            setPageSize(size)
            setPage(1)
          },
          unitLabel: 'thiết bị',
        }}
      />
    </PageContainer>
  )
}
