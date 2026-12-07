import { useMemo } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnServers } from '../hooks/use-vpn'
import type { VpnServer } from '../types/vpn'

/** Mã trạng thái "đang dùng" của máy chủ (bộ mã `vpn_active_status`). */
const ACTIVE = 1

/** Địa chỉ hiển thị: tên miền chính nếu có (như webvpn), không thì host:cổng. */
function addressOf(server: VpnServer): string {
  const primary = server.domains.find((d) => d.is_primary) ?? server.domains[0]
  if (primary) return primary.name
  return server.port ? `${server.host}:${server.port}` : server.host
}

/**
 * Máy chủ kế toán — bố cục theo trang quản trị webvpn (Tên · Địa chỉ · Trạng thái · Thiết bị), thêm phạm vi truy cập và
 * số người có quyền để khỏi phải sang ma trận đếm (duoc-CR-805). Danh mục nhỏ nên không phân trang.
 */
export function VpnServerListPage() {
  const { title, description } = getVpnSection('servers')
  const { data, isLoading, isError, refetch } = useVpnServers()

  const columns = useMemo<DataTableColumn<VpnServer>[]>(
    () => [
      {
        key: 'name',
        header: 'Tên máy chủ',
        width: 200,
        hideable: false,
        cell: (s) => <span className="font-medium">{s.name}</span>,
      },
      {
        key: 'address',
        header: 'Địa chỉ',
        width: 280,
        cell: (s) => <span className="text-muted-foreground tabular-nums">{addressOf(s)}</span>,
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 130,
        cell: (s) => <Badge variant={s.status === ACTIVE ? 'default' : 'secondary'}>{s.status_label}</Badge>,
      },
      {
        key: 'peer',
        header: 'Thiết bị',
        width: 140,
        cell: (s) =>
          s.has_peer ? <Badge variant="outline">Đã liên kết</Badge> : <span className="text-muted-foreground">Chưa gắn</span>,
      },
      {
        key: 'scopes',
        header: 'Phạm vi truy cập',
        width: 320,
        wrap: true,
        cell: (s) =>
          s.scopes.length ? (
            <div className="flex flex-wrap gap-1">
              {s.scopes.map((o) => (
                <Badge key={`${o.kind}-${o.code}-${o.name}`} variant="secondary">
                  {o.name}
                </Badge>
              ))}
            </div>
          ) : (
            <span className="text-muted-foreground">Chưa phân loại</span>
          ),
      },
      { key: 'allowed_count', header: 'Người có quyền', width: 140, align: 'right', cell: (s) => s.allowed_count },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader title={title} description={description} />
      <DataTable
        fillHeight
        idColumn={false}
        columns={columns}
        rows={data}
        getRowId={(s) => s.id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage="Chưa có máy chủ nào."
        storageKey="accounting.vpn-servers"
      />
    </PageContainer>
  )
}
