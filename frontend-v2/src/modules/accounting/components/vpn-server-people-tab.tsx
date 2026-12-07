import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { Badge } from '@/shared/ui/badge'
import { Input } from '@/shared/ui/input'
import { Tabs, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { useVpnAccessMatrix, useVpnOverview } from '../hooks/use-vpn'
import type { VpnAccessRow, VpnServer } from '../types/vpn'
import { getInitials } from '../utils/vpn-format'
import { VpnAccessMonitorCard } from './vpn-access-monitor-card'
import { VpnAccessSwitch } from './vpn-access-switch'

type PeopleView = 'all' | 'online'

/**
 * Tab **Người có quyền** của trang chi tiết máy chủ (anh Được 07/12/2026: "hiện danh sách user nào đang được truy cập
 * server"; "nhiều user thì sao"; chốt bố cục chia tab): bảng rộng `DataTable` — Mã NV · Họ tên · Công ty · Phòng ban ·
 * Trạng thái · công tắc quyền — TÌM và PHÂN TRANG ngay tại máy chủ (`GET /api/vpn/access/matrix?server_id=…`, lọc theo
 * phạm vi được xem) nên hàng nghìn người vẫn nhẹ. Nút **Đang kết nối** chuyển sang bảng Giám sát truy cập của riêng máy
 * này (IP, thời gian truy cập, nút Ngắt). Công tắc thu quyền ngay tại chỗ; thêm người thì làm ở Quyền kết nối.
 */
export function VpnServerPeopleTab({ server }: { server: VpnServer }) {
  const [view, setView] = useState<PeopleView>('all')
  const [search, setSearch] = useState('')
  const [pageSize, setPageSize] = useState(20)
  const debounced = useDebouncedValue(search.trim())
  const [page, setPage] = usePageResetOnFilterChange([debounced, pageSize])
  const { data, isLoading, isError, refetch } = useVpnAccessMatrix({
    page,
    page_size: pageSize,
    server_id: server.id,
    search: debounced || undefined,
  })
  const overview = useVpnOverview()

  //  Phiên đang mở tới ĐÚNG máy này (bản gương ghi tên máy chủ, không ghi id).
  const onlineSessions = useMemo(
    () => (overview.data?.sessions?.active ?? []).filter((s) => s.server_name === server.name),
    [overview.data?.sessions?.active, server.name],
  )
  const onlineIds = useMemo(
    () => new Set(onlineSessions.map((s) => s.person?.remote_user_id)),
    [onlineSessions],
  )

  const columns = useMemo<DataTableColumn<VpnAccessRow>[]>(
    () => [
      {
        key: 'code',
        header: 'Mã NV',
        width: 110,
        hideable: false,
        cell: (r) => <span className="font-medium">{r.employee_code}</span>,
      },
      {
        key: 'name',
        header: 'Họ tên',
        width: 240,
        hideable: false,
        cell: (r) => (
          <div className="flex min-w-0 items-center gap-2">
            <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-semibold text-primary">
              {getInitials(r.full_name)}
            </span>
            <Link
              to={appRoutes.accounting.vpnPerson(r.remote_user_id)}
              className="truncate font-medium hover:underline"
              onClick={(e) => e.stopPropagation()}
            >
              {r.full_name}
            </Link>
          </div>
        ),
      },
      { key: 'company', header: 'Công ty', width: 260, wrap: true, cell: (r) => r.company_name },
      { key: 'department', header: 'Phòng ban', width: 180, cell: (r) => r.department_name },
      {
        key: 'online',
        header: 'Trạng thái',
        width: 130,
        cell: (r) =>
          onlineIds.has(r.remote_user_id) ? (
            <Badge className="bg-emerald-600 text-white hover:bg-emerald-600">Đang kết nối</Badge>
          ) : (
            <span className="text-muted-foreground">—</span>
          ),
      },
      {
        key: 'access',
        header: 'Quyền',
        width: 90,
        align: 'center',
        hideable: false,
        cell: (r) => (
          <VpnAccessSwitch
            remoteUserId={r.remote_user_id}
            serverId={server.id}
            serverName={server.name}
            personName={r.full_name}
            allowed={Boolean(r.cells[String(server.id)]?.allowed)}
            syncState={r.cells[String(server.id)]?.sync_state}
          />
        ),
      },
    ],
    [onlineIds, server.id, server.name],
  )

  const switcher = (
    <Tabs value={view} onValueChange={(v) => setView(v as PeopleView)}>
      <TabsList>
        <TabsTrigger value="all">Tất cả ({server.allowed_count})</TabsTrigger>
        <TabsTrigger value="online">
          <span className="size-2 rounded-full bg-emerald-500" aria-hidden />
          Đang kết nối ({onlineSessions.length})
        </TabsTrigger>
      </TabsList>
    </Tabs>
  )

  if (view === 'online') {
    return (
      <div className="grid gap-3">
        {switcher}
        <VpnAccessMonitorCard
          sessions={onlineSessions}
          total={onlineSessions.length}
          isLoading={overview.isLoading}
          isFetching={overview.isFetching}
          onRefresh={() => overview.refetch()}
        />
      </div>
    )
  }

  return (
    <div className="grid gap-3">
      {switcher}
      <DataTable
        idColumn={false}
        columns={columns}
        rows={data?.items}
        getRowId={(r) => r.remote_user_id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage={
          debounced ? 'Không có ai khớp từ khóa.' : 'Chưa ai được cấp quyền vào máy này.'
        }
        storageKey="accounting.vpn-server-people"
        filtersActive={Boolean(debounced)}
        onResetFilters={() => setSearch('')}
        toolbar={
          <div className="relative w-72">
            <Search
              className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground"
              aria-hidden
            />
            <Input
              className="pl-8"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Tìm theo mã NV, họ tên…"
              aria-label="Tìm người có quyền"
            />
          </div>
        }
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'người',
        }}
      />
    </div>
  )
}
