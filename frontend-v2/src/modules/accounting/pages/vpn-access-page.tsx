import { Search, UserPlus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn, createSelectionColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { cn } from '@/shared/utils/cn'
import { VpnAccessBulkBar } from '../components/vpn-access-bulk-bar'
import { VpnAccountCreateDialog } from '../components/vpn-account-create-dialog'
import { VpnAccessSwitch } from '../components/vpn-access-switch'
import { VpnFilterSelect } from '../components/vpn-filter-select'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnAccessMatrix } from '../hooks/use-vpn'
import { useVpnActionGate } from '../hooks/use-vpn-admin'
import type { VpnAccessRow } from '../types/vpn'
import { getInitials } from '../utils/vpn-format'
import { VPN_FILTER_ALL, toVpnFilterOptions } from '../utils/vpn-filter-options'

/**
 * Phân quyền kết nối — ma trận nhân viên × máy chủ, bố cục y như trang quản trị webvpn (anh Được 07/12/2026: *"làm UI
 * lại"*): Mã NV · Họ tên · Công ty · Phòng ban, mỗi máy chủ một công tắc. Gạt = ghi ERP + chờ gửi sang webvpn (chấm
 * vàng); quyền thật trên app VPN đổi khi có chiều ERP gửi sang (phase 05 của kế hoạch duoc-CR-805).
 *
 * Người có `vpn_access.write` thấy cột tick chọn: tick người (giữ qua các trang; không tô nền dòng vì làm mờ công tắc) thì hiện thanh NỔI
 * cấp / thu quyền HÀNG LOẠT `VpnAccessBulkBar` ở đáy màn, hàng lọc giữ nguyên (anh Được 07/12/2026: "cấp phép đồng loạt thay vì click từng cái").
 */
export function VpnAccessPage() {
  const { title, description } = getVpnSection('access')
  const navigate = useNavigate()
  const { can } = usePermission()
  const canBulk = can('vpn_access', 'write')
  //  Cấp tài khoản app VPN cho nhân sự ERP (08/12/2026) — gửi sang webvpn nên cần đồng bộ hai chiều.
  const createAccount = useVpnActionGate('vpn_access', 'create')
  const [creatingAccount, setCreatingAccount] = useState(false)
  const { selectedIds, toggleRow, toggleAllOnPage, clear } = useRowSelection()
  const [search, setSearch] = useState('')
  const [companyId, setCompanyId] = useState(VPN_FILTER_ALL)
  const [departmentId, setDepartmentId] = useState(VPN_FILTER_ALL)
  const [serverId, setServerId] = useState(VPN_FILTER_ALL)
  const [pageSize, setPageSize] = useState(20)
  const debounced = useDebouncedValue(search.trim())
  const [page, setPage] = usePageResetOnFilterChange([
    debounced,
    companyId,
    departmentId,
    serverId,
    pageSize,
  ])
  const { data, isLoading, isError, refetch } = useVpnAccessMatrix({
    page,
    page_size: pageSize,
    search: debounced || undefined,
    company_id: Number(companyId) || undefined,
    department_id: Number(departmentId) || undefined,
    server_id: Number(serverId) || undefined,
  })

  const servers = data?.servers
  const idsOnPage = useMemo(() => (data?.items ?? []).map((r) => r.remote_user_id), [data?.items])
  const allOnPageSelected = idsOnPage.length > 0 && idsOnPage.every((id) => selectedIds.has(id))
  const someOnPageSelected = idsOnPage.some((id) => selectedIds.has(id))
  const columns = useMemo<DataTableColumn<VpnAccessRow>[]>(
    () => [
      ...(canBulk
        ? [
            createSelectionColumn<VpnAccessRow>({
              getRowId: (r) => r.remote_user_id,
              selectedIds,
              onToggleRow: toggleRow,
              onToggleAllOnPage: () => toggleAllOnPage(idsOnPage),
              allOnPageSelected,
              someOnPageSelected,
              getRowLabel: (r) => r.full_name,
            }),
          ]
        : []),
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
            <div className="min-w-0">
              <div className="truncate">{r.full_name}</div>
              {!r.matched && (
                <div className="truncate text-xs text-amber-600 dark:text-amber-400">
                  Chưa khớp nhân sự ERP
                </div>
              )}
            </div>
          </div>
        ),
      },
      { key: 'company', header: 'Công ty', width: 260, wrap: true, cell: (r) => r.company_name },
      { key: 'department', header: 'Phòng ban', width: 180, cell: (r) => r.department_name },
      ...(servers ?? []).map<DataTableColumn<VpnAccessRow>>((s) => ({
        key: `server_${s.id}`,
        header: s.name,
        width: 120,
        align: 'center',
        cell: (r) => (
          <VpnAccessSwitch
            remoteUserId={r.remote_user_id}
            serverId={s.id}
            serverName={s.name}
            personName={r.full_name}
            allowed={Boolean(r.cells[String(s.id)]?.allowed)}
            syncState={r.cells[String(s.id)]?.sync_state}
          />
        ),
      })),
    ],
    [
      servers,
      canBulk,
      selectedIds,
      toggleRow,
      toggleAllOnPage,
      idsOnPage,
      allOnPageSelected,
      someOnPageSelected,
    ],
  )

  const filtered =
    Boolean(debounced) ||
    companyId !== VPN_FILTER_ALL ||
    departmentId !== VPN_FILTER_ALL ||
    serverId !== VPN_FILTER_ALL
  return (
    <PageContainer fill className={cn(selectedIds.size > 0 && 'pb-20 lg:pb-20')}>
      <PageHeader
        title={title}
        description={description}
        actions={
          createAccount.visible && (
            <span title={createAccount.hint}>
              <Button type="button" disabled={createAccount.disabled} onClick={() => setCreatingAccount(true)}>
                <UserPlus aria-hidden />
                Cấp tài khoản VPN
              </Button>
            </span>
          )
        }
      />
      <DataTable
        fillHeight
        idColumn={false}
        columns={columns}
        rows={data?.items}
        getRowId={(r) => r.remote_user_id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage={
          filtered ? 'Không có nhân sự nào khớp bộ lọc.' : 'Chưa có nhân sự nào đồng bộ từ webvpn.'
        }
        storageKey="accounting.vpn-access"
        onRowClick={(r) => navigate(appRoutes.accounting.vpnPerson(r.remote_user_id))}
        getRowHref={(r) => appRoutes.accounting.vpnPerson(r.remote_user_id)}
        filtersActive={filtered}
        onResetFilters={() => {
          setSearch('')
          setCompanyId(VPN_FILTER_ALL)
          setDepartmentId(VPN_FILTER_ALL)
          setServerId(VPN_FILTER_ALL)
        }}
        toolbar={
          <>
            <div className="relative w-72">
              <Search
                className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground"
                aria-hidden
              />
              <Input
                className="pl-9"
                placeholder="Tìm kiếm theo mã NV, họ tên..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <VpnFilterSelect
              className="w-56"
              value={companyId}
              onChange={setCompanyId}
              allLabel="Tất cả Công ty"
              searchPlaceholder="Tìm công ty…"
              options={toVpnFilterOptions(data?.filters?.companies)}
            />
            <VpnFilterSelect
              className="w-48"
              value={departmentId}
              onChange={setDepartmentId}
              allLabel="Tất cả Phòng ban"
              searchPlaceholder="Tìm phòng ban…"
              options={toVpnFilterOptions(data?.filters?.departments)}
            />
            <VpnFilterSelect
              className="w-48"
              value={serverId}
              onChange={setServerId}
              allLabel="Tất cả Quyền VPN"
              searchPlaceholder="Tìm máy chủ…"
              options={(servers ?? []).map((s) => ({
                value: String(s.id),
                label: `Có quyền ${s.name}`,
              }))}
            />
          </>
        }
        pagination={{
          page,
          pageSize,
          total: data?.total ?? 0,
          onPageChange: setPage,
          onPageSizeChange: setPageSize,
          unitLabel: 'nhân sự',
        }}
      />
      {selectedIds.size > 0 && (
        <VpnAccessBulkBar selectedIds={[...selectedIds]} servers={servers ?? []} onClear={clear} />
      )}
      {creatingAccount && <VpnAccountCreateDialog onClose={() => setCreatingAccount(false)} />}
    </PageContainer>
  )
}
