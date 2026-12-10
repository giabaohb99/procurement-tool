import { Search, UserPlus } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn, createSelectionColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { cn } from '@/shared/utils/cn'
import { VpnAccessBulkBar } from '../components/vpn-access-bulk-bar'
import { VpnAccessCard } from '../components/vpn-access-card'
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

  //  Điện thoại: THẺ thay ma trận (duoc-CR-806) — xem `VpnAccessCard`. Thẻ chứa công tắc + ô tick nên bảng KHÔNG được
  //  bọc thẻ trong nút bấm dòng: ở khổ hẹp bỏ `onRowClick`, sang chi tiết bằng liên kết ở tên người.
  const isMobile = useIsMobile()

  const filtered =
    Boolean(debounced) ||
    companyId !== VPN_FILTER_ALL ||
    departmentId !== VPN_FILTER_ALL ||
    serverId !== VPN_FILTER_ALL
  return (
    <PageContainer fill className={cn('max-md:h-auto', selectedIds.size > 0 && 'pb-20 lg:pb-20')}>
      <PageHeader
        title={title}
        //  Khổ hẹp: ẩn mô tả, nút chính giãn hết hàng (cùng luật `CrudListPage`, duoc-CR-806).
        description={description ? <span className="max-md:hidden">{description}</span> : undefined}
        actions={
          createAccount.visible && (
            <span title={createAccount.hint} className="max-md:w-full">
              <Button
                type="button"
                className="max-md:w-full"
                disabled={createAccount.disabled}
                onClick={() => setCreatingAccount(true)}
              >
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
        onRowClick={
          isMobile ? undefined : (r) => navigate(appRoutes.accounting.vpnPerson(r.remote_user_id))
        }
        mobileCard={(r: VpnAccessRow) => (
          <VpnAccessCard
            row={r}
            servers={servers ?? []}
            selected={canBulk ? selectedIds.has(r.remote_user_id) : undefined}
            onToggleSelected={canBulk ? () => toggleRow(r.remote_user_id) : undefined}
          />
        )}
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
            <div className="relative min-w-0 flex-1 sm:w-72 sm:flex-none">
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
            {/*  Khổ hẹp: ba ô chọn xếp lưới (Công ty | Phòng ban, Quyền VPN cả hàng) thay bề rộng cố định tràn ngang;
                 từ `sm` khối bọc biến mất (`sm:contents`) và ba ô đứng hàng ngang như cũ. `order-last`: lưới xuống dưới cùng để nút Tải lại
                 của bảng đứng cạnh ô tìm thay vì lẻ loi một hàng. */}
            <div className="grid w-full grid-cols-2 gap-2 max-sm:order-last sm:contents">
              <VpnFilterSelect
                className="w-full sm:w-56"
                value={companyId}
                onChange={setCompanyId}
                allLabel="Tất cả Công ty"
                searchPlaceholder="Tìm công ty…"
                options={toVpnFilterOptions(data?.filters?.companies)}
              />
              <VpnFilterSelect
                className="w-full sm:w-48"
                value={departmentId}
                onChange={setDepartmentId}
                allLabel="Tất cả Phòng ban"
                searchPlaceholder="Tìm phòng ban…"
                options={toVpnFilterOptions(data?.filters?.departments)}
              />
              <VpnFilterSelect
                className="col-span-2 w-full sm:w-48"
                value={serverId}
                onChange={setServerId}
                allLabel="Tất cả Quyền VPN"
                searchPlaceholder="Tìm máy chủ…"
                options={(servers ?? []).map((s) => ({
                  value: String(s.id),
                  label: `Có quyền ${s.name}`,
                }))}
              />
            </div>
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
