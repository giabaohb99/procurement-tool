import { Plus } from 'lucide-react'
import { useMemo, useState } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { VPN_ACTIVE_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { VpnServerDomainsDialog } from '../components/vpn-server-domains-dialog'
import { VpnServerFormDialog } from '../components/vpn-server-form-dialog'
import { VpnServerRowActions } from '../components/vpn-server-row-actions'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnServers } from '../hooks/use-vpn'
import { useVpnActionGate } from '../hooks/use-vpn-admin'
import type { VpnServer } from '../types/vpn'

/** Hộp đang mở: thêm mới (`server` null), sửa, hoặc tên miền của một máy. Mỗi lúc một hộp. */
type OpenDialog = { kind: 'form'; serverId: number | null } | { kind: 'domains'; serverId: number } | null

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
 */
export function VpnServerListPage() {
  const { title, description } = getVpnSection('servers')
  const { data, isLoading, isError, refetch } = useVpnServers()
  const create = useVpnActionGate('vpn_server', 'create')
  const [dialog, setDialog] = useState<OpenDialog>(null)
  //  Hộp đọc máy chủ từ danh sách đang nạp (theo id), nên lượt nạp lại sau webhook cập nhật luôn nội dung hộp.
  const dialogServer = dialog?.serverId ? data?.find((s) => s.id === dialog.serverId) : undefined
  const close = () => setDialog(null)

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
        cell: (s) => (
          <VpnServerRowActions
            server={s}
            onEdit={(row) => setDialog({ kind: 'form', serverId: row.id })}
            onDomains={(row) => setDialog({ kind: 'domains', serverId: row.id })}
          />
        ),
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
              <Button type="button" disabled={create.disabled} onClick={() => setDialog({ kind: 'form', serverId: null })}>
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
      />
      {dialog?.kind === 'form' && (dialog.serverId === null || dialogServer) && (
        <VpnServerFormDialog server={dialogServer} onClose={close} />
      )}
      {dialog?.kind === 'domains' && dialogServer && <VpnServerDomainsDialog server={dialogServer} onClose={close} />}
    </PageContainer>
  )
}
