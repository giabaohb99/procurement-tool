import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { VPN_ACTIVE_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { VpnServerFormDialog } from '../components/vpn-server-form-dialog'
import { VpnServerRowActions } from '../components/vpn-server-row-actions'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnServers } from '../hooks/use-vpn'
import { useVpnActionGate } from '../hooks/use-vpn-admin'
import type { VpnServer } from '../types/vpn'

/** Địa chỉ hiển thị: tên miền chính nếu có (như webvpn), không thì host:cổng. */
function addressOf(server: VpnServer): string {
  const primary = server.domains.find((d) => d.is_primary) ?? server.domains[0]
  if (primary) return primary.name
  return server.port ? `${server.host}:${server.port}` : server.host
}

/**
 * Máy chủ kế toán — bố cục theo trang quản trị webvpn (Tên · Địa chỉ · Trạng thái · Thiết bị), thêm phạm vi truy cập và
 * số người có quyền để khỏi phải sang ma trận đếm (duoc-CR-805). Danh mục nhỏ nên không phân trang.
 * Người có quyền thêm / sửa / xóa máy chủ — mỗi thao tác gửi đồng bộ sang webvpn, bản gương đổi theo sau vài giây.
 * Bấm một dòng mở trang chi tiết (như webvpn): sửa thông tin, thiết bị, phạm vi, tên miền đều làm ở đó; hộp thoại chỉ
 * còn dùng để THÊM máy chủ.
 */
export function VpnServerListPage() {
  const { title, description } = getVpnSection('servers')
  const { data, isLoading, isError, refetch } = useVpnServers()
  const create = useVpnActionGate('vpn_server', 'create')
  const navigate = useNavigate()
  const [creating, setCreating] = useState(false)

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
        cell: (s) => <Badge variant={s.status === VPN_ACTIVE_STATUS_CODE.ACTIVE ? 'default' : 'secondary'}>{s.status_label}</Badge>,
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
                <Badge key={`${o.kind}-${o.id}`} variant="secondary">
                  {o.name}
                </Badge>
              ))}
            </div>
          ) : (
            <span className="text-muted-foreground">Chưa phân loại</span>
          ),
      },
      { key: 'allowed_count', header: 'Người có quyền', width: 140, align: 'right', cell: (s) => s.allowed_count },
      {
        key: 'actions',
        header: '',
        width: 56,
        align: 'right',
        hideable: false,
        stickyRight: true,
        cell: (s) => <VpnServerRowActions server={s} />,
      },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title={title}
        description={description}
        actions={
          create.visible && (
            <span title={create.hint}>
              <Button type="button" disabled={create.disabled} onClick={() => setCreating(true)}>
                <Plus aria-hidden />
                Thêm máy chủ
              </Button>
            </span>
          )
        }
      />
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
        onRowClick={(s) => navigate(appRoutes.accounting.vpnServer(s.id))}
        getRowHref={(s) => appRoutes.accounting.vpnServer(s.id)}
      />
      {creating && <VpnServerFormDialog onClose={() => setCreating(false)} />}
    </PageContainer>
  )
}
