import { Globe, Laptop, PlugZap, Server } from 'lucide-react'
import type { ReactNode } from 'react'
import { useParams } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { PageContainer } from '@/shared/ui/page-container'
import { StatCard } from '@/shared/ui/stat-card'
import { Switch } from '@/shared/ui/switch'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import {
  vpnAppSessionColumns,
  vpnDeviceColumns,
  vpnIpColumns,
  vpnSessionColumns,
} from '../config/vpn-person-columns'
import { useVpnPerson } from '../hooks/use-vpn'
import { getInitials } from '../utils/vpn-format'

/** Bảng của một thẻ tab; `rows === null` = người xem không có quyền đọc phần này. */
function TabTable<T>(props: {
  rows: T[] | null | undefined
  columns: DataTableColumn<T>[]
  getRowId: (row: T) => string | number
  empty: string
  storageKey: string
  isLoading: boolean
}): ReactNode {
  if (props.rows === null) {
    return <p className="py-8 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem phần này.</p>
  }
  return (
    <DataTable
      idColumn={false}
      columns={props.columns}
      rows={props.rows}
      getRowId={props.getRowId}
      isLoading={props.isLoading}
      emptyMessage={props.empty}
      storageKey={props.storageKey}
    />
  )
}

/**
 * Chi tiết một nhân sự trên webvpn (anh Được 07/12/2026: *"nhấn vào 1 ns coi lịch sử đăng nhập trên thiết bị nào, các
 * máy chủ đang kết nối, danh sách thiết bị, ip"*). Mở từ ma trận Quyền kết nối. Chỉ xem — bản gương đồng bộ từ webvpn.
 */
export function VpnPersonDetailPage() {
  const remoteUserId = Number(useParams().remoteUserId) || 0
  const { data, isLoading, isError } = useVpnPerson(remoteUserId)
  const person = data?.person
  const allowedCount = data?.access.filter((a) => a.allowed).length ?? 0

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.accounting.vpnAccess}
        backLabel="Về Quyền kết nối"
        title={person?.full_name ?? (isError ? 'Không tìm thấy nhân sự' : 'Đang tải…')}
        badges={
          person && (
            <>
              {data?.remote_role_label && <Badge variant="secondary">{data.remote_role_label}</Badge>}
              {person.remote_status_label && <Badge variant="outline">{person.remote_status_label}</Badge>}
              {!person.matched && <Badge variant="outline">Chưa khớp nhân sự ERP</Badge>}
            </>
          )
        }
      />

      {person && (
        <div className="mb-4 flex flex-wrap items-center gap-3 text-sm text-muted-foreground">
          <span className="flex size-10 items-center justify-center rounded-full bg-primary/10 text-sm font-semibold text-primary">
            {getInitials(person.full_name)}
          </span>
          <span className="font-medium text-foreground">{person.employee_code}</span>
          {person.email && <span>· {person.email}</span>}
          {person.company_name && <span>· {person.company_name}</span>}
          {person.department_name && <span>· {person.department_name}</span>}
        </div>
      )}

      <div className="mb-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard icon={Server} label="Máy chủ có quyền" value={allowedCount} loading={isLoading} />
        <StatCard icon={PlugZap} label="Đang kết nối" value={data?.active_sessions?.length ?? 0} loading={isLoading} />
        <StatCard icon={Laptop} label="Thiết bị" value={data?.devices?.length ?? 0} loading={isLoading} />
        <StatCard icon={Globe} label="IP đã dùng" value={data?.ips?.length ?? 0} loading={isLoading} />
      </div>

      <Tabs defaultValue="servers">
        <TabsList>
          <TabsTrigger value="servers">Máy chủ</TabsTrigger>
          <TabsTrigger value="logins">Lịch sử đăng nhập</TabsTrigger>
          <TabsTrigger value="sessions">Lịch sử kết nối</TabsTrigger>
          <TabsTrigger value="devices">Thiết bị</TabsTrigger>
          <TabsTrigger value="ips">Địa chỉ IP</TabsTrigger>
        </TabsList>

        <TabsContent value="servers" className="space-y-3">
          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
            {(data?.access ?? []).map((a) => {
              const live = data?.active_sessions?.find((s) => s.server_name === a.server_name)
              return (
                <div key={a.server_id} className="flex items-center justify-between rounded-lg border p-3">
                  <div>
                    <div className="font-medium">{a.server_name}</div>
                    <div className="text-xs text-muted-foreground">
                      {live ? `Đang kết nối từ ${live.client_ip || 'IP không rõ'}` : a.allowed ? 'Có quyền, không kết nối' : 'Không có quyền'}
                    </div>
                  </div>
                  <Switch checked={a.allowed} disabled aria-label={`Quyền ${a.server_name}`} />
                </div>
              )
            })}
          </div>
          <TabTable
            rows={data?.active_sessions}
            columns={vpnSessionColumns}
            getRowId={(s) => s.id}
            empty="Hiện không kết nối máy chủ nào."
            storageKey="accounting.vpn-person.active"
            isLoading={isLoading}
          />
        </TabsContent>
        <TabsContent value="logins">
          <TabTable
            rows={data?.app_sessions}
            columns={vpnAppSessionColumns}
            getRowId={(a) => a.id}
            empty="Chưa có lần đăng nhập app nào."
            storageKey="accounting.vpn-person.logins"
            isLoading={isLoading}
          />
        </TabsContent>
        <TabsContent value="sessions">
          <TabTable
            rows={data?.sessions}
            columns={vpnSessionColumns}
            getRowId={(s) => s.id}
            empty="Chưa kết nối máy chủ nào."
            storageKey="accounting.vpn-person.sessions"
            isLoading={isLoading}
          />
        </TabsContent>
        <TabsContent value="devices">
          <TabTable
            rows={data?.devices}
            columns={vpnDeviceColumns}
            getRowId={(d) => d.id}
            empty="Chưa ghi danh thiết bị nào."
            storageKey="accounting.vpn-person.devices"
            isLoading={isLoading}
          />
        </TabsContent>
        <TabsContent value="ips">
          <TabTable
            rows={data?.ips}
            columns={vpnIpColumns}
            getRowId={(i) => i.ip}
            empty="Chưa ghi nhận IP nào."
            storageKey="accounting.vpn-person.ips"
            isLoading={isLoading}
          />
        </TabsContent>
      </Tabs>
    </PageContainer>
  )
}
