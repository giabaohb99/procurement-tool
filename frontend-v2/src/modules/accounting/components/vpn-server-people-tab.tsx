import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn, createSelectionColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
import { Badge } from '@/shared/ui/badge'
import { Input } from '@/shared/ui/input'
import { formatDateTime } from '@/shared/utils/format-date'
import { useVpnAccessMatrix } from '../hooks/use-vpn'
import type { VpnAccessRow, VpnServer } from '../types/vpn'
import { VPN_FILTER_ALL, toVpnFilterOptions } from '../utils/vpn-filter-options'
import { getInitials } from '../utils/vpn-format'
import { getVpnSessionLabel } from '../utils/vpn-session-label'
import { VpnAccessBulkBar } from './vpn-access-bulk-bar'
import { VpnAccessSwitch } from './vpn-access-switch'
import { VpnFilterSelect } from './vpn-filter-select'
import { VpnKillSessionButton } from './vpn-kill-session-button'
import { VpnServerPersonCard } from './vpn-server-person-card'

/**
 * Tab **Người có quyền** của trang chi tiết máy chủ (anh Được 07/12/2026: "hiện danh sách user nào đang được truy cập
 * server"; "nhiều user thì sao"; chốt bố cục chia tab): bảng rộng `DataTable` — Mã NV · Họ tên · Công ty · Phòng ban ·
 * Phiên · công tắc quyền — TÌM, LỌC (Công ty · Phòng ban · Phiên, anh Được: "thêm mấy cái filter nữa") và PHÂN TRANG ngay tại máy chủ (`GET /api/vpn/access/matrix?server_id=…`, lọc theo
 * phạm vi được xem) nên hàng nghìn người vẫn nhẹ. MỘT bảng, không chia Tất cả / Đang kết nối nữa (anh Được 07/12/2026:
 * "tất cả và đang kết nối chung 1 table nha", "ko cần chia tab nữa"): máy chủ trả kèm phiên đang mở của từng người tới
 * máy này (IP, thiết bị, giờ nối) nên cột Phiên có nút Ngắt; người không đọc được phiên thì cột luôn trống. Công tắc thu
 * quyền ngay tại chỗ; thêm người thì làm ở Quyền kết nối.
 *
 * Người có `vpn_access.write` thấy cột tick chọn (giữ qua các trang) → thanh NỔI cấp / thu quyền HÀNG LOẠT cho đúng máy
 * này, dùng chung `VpnAccessBulkBar` của ma trận (anh Được 08/12/2026: "chọn nhiều, bulk edit"). Chỉ THU quyền
 * (`revokeOnly`): ai trong danh sách cũng đã có quyền vào máy này.
 */
/** Ô lọc Phiên: '1' = đang kết nối, '2' = không kết nối (gửi `connected=true/false`). */
const SESSION_FILTER_OPTIONS = [
  { value: '1', label: 'Đang kết nối' },
  { value: '2', label: 'Không kết nối' },
]

export function VpnServerPeopleTab({ server }: { server: VpnServer }) {
  const { can } = usePermission()
  //  Thiếu quyền đọc phiên thì máy chủ không trả phiên nào — ô lọc Phiên vô nghĩa, không bày.
  const canReadSessions = can('vpn_session', 'read')
  const canBulk = can('vpn_access', 'write')
  const { selectedIds, toggleRow, toggleAllOnPage, clear } = useRowSelection()
  const [search, setSearch] = useState('')
  const [companyId, setCompanyId] = useState(VPN_FILTER_ALL)
  const [departmentId, setDepartmentId] = useState(VPN_FILTER_ALL)
  const [sessionFilter, setSessionFilter] = useState(VPN_FILTER_ALL)
  const [pageSize, setPageSize] = useState(20)
  const debounced = useDebouncedValue(search.trim())
  const [page, setPage] = usePageResetOnFilterChange([
    debounced,
    companyId,
    departmentId,
    sessionFilter,
    pageSize,
  ])
  const { data, isLoading, isError, refetch } = useVpnAccessMatrix({
    page,
    page_size: pageSize,
    server_id: server.id,
    search: debounced || undefined,
    company_id: Number(companyId) || undefined,
    department_id: Number(departmentId) || undefined,
    connected: sessionFilter === VPN_FILTER_ALL ? undefined : sessionFilter === '1',
  })
  const filtered =
    Boolean(debounced) ||
    companyId !== VPN_FILTER_ALL ||
    departmentId !== VPN_FILTER_ALL ||
    sessionFilter !== VPN_FILTER_ALL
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
        key: 'session',
        header: 'Phiên',
        width: 260,
        cell: (r) =>
          r.session ? (
            <div className="grid gap-0.5">
              <Badge className="w-fit bg-emerald-600 text-white hover:bg-emerald-600">
                Đang kết nối
              </Badge>
              <span className="truncate text-xs text-muted-foreground">
                {[r.session.client_ip, r.session.device_name].filter(Boolean).join(' · ') || '—'}
              </span>
              <span className="text-xs text-muted-foreground">
                Từ {formatDateTime(r.session.connected_at)}
              </span>
            </div>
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
      {
        key: 'kill',
        header: '',
        width: 90,
        align: 'right',
        hideable: false,
        cell: (r) =>
          r.session ? (
            <VpnKillSessionButton
              sessionId={r.session.id}
              label={getVpnSessionLabel(r, server.name)}
            />
          ) : null,
      },
    ],
    [
      server.id,
      server.name,
      canBulk,
      selectedIds,
      toggleRow,
      toggleAllOnPage,
      idsOnPage,
      allOnPageSelected,
      someOnPageSelected,
    ],
  )

  return (
    <>
      <DataTable
        idColumn={false}
        columns={columns}
        rows={data?.items}
        getRowId={(r) => r.remote_user_id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage={filtered ? 'Không có ai khớp bộ lọc.' : 'Chưa ai được cấp quyền vào máy này.'}
        storageKey="accounting.vpn-server-people"
        //  Điện thoại: THẺ thay bảng (duoc-CR-806) — xem `VpnServerPersonCard`.
        mobileCard={(r: VpnAccessRow) => (
          <VpnServerPersonCard
            row={r}
            server={server}
            selected={canBulk ? selectedIds.has(r.remote_user_id) : undefined}
            onToggleSelected={canBulk ? () => toggleRow(r.remote_user_id) : undefined}
          />
        )}
        filtersActive={filtered}
        onResetFilters={() => {
          setSearch('')
          setCompanyId(VPN_FILTER_ALL)
          setDepartmentId(VPN_FILTER_ALL)
          setSessionFilter(VPN_FILTER_ALL)
        }}
        toolbar={
          <>
            <div className="relative min-w-0 flex-1 sm:w-72 sm:flex-none">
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
            {/*  Khổ hẹp: lưới 2 cột (Công ty | Phòng ban, Phiên cả hàng) xuống cuối để nút Tải lại đứng cạnh ô tìm; từ `sm`
                 khối bọc biến mất (`sm:contents`) — cùng khuôn màn Quyền kết nối. */}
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
              {canReadSessions && (
                <VpnFilterSelect
                  className="col-span-2 w-full sm:w-44"
                  value={sessionFilter}
                  onChange={setSessionFilter}
                  allLabel="Tất cả Phiên"
                  searchPlaceholder="Tìm…"
                  options={SESSION_FILTER_OPTIONS}
                />
              )}
            </div>
          </>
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
      {selectedIds.size > 0 && (
        <VpnAccessBulkBar
          selectedIds={[...selectedIds]}
          servers={[{ id: server.id, name: server.name }]}
          onClear={clear}
          revokeOnly
        />
      )}
    </>
  )
}
