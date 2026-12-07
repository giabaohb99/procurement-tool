import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchSelect } from '@/shared/ui/search-select'
import { VpnAccessSwitch } from '../components/vpn-access-switch'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnAccessMatrix } from '../hooks/use-vpn'
import type { VpnAccessRow, VpnFilterOption } from '../types/vpn'
import { getInitials } from '../utils/vpn-format'

/** Giá trị "không lọc" của ô chọn — Select của shadcn không nhận chuỗi rỗng; `0` không phải id nào. */
const ALL = '0'

interface FilterSelectProps {
  value: string
  onChange: (value: string) => void
  allLabel: string
  searchPlaceholder: string
  options: { value: string; label: string }[]
  className?: string
}

/**
 * Ô lọc có ô tìm bên trong (anh Được 07/12/2026) — dùng lại `SearchSelect` chung. Dòng đầu "Tất cả …" để bỏ lọc;
 * nút xóa trên ô cũng về "Tất cả".
 */
function FilterSelect({ value, onChange, allLabel, searchPlaceholder, options, className }: FilterSelectProps) {
  return (
    <SearchSelect
      className={className}
      value={value}
      onChange={(next) => onChange(next || ALL)}
      clearable={value !== ALL}
      placeholder={allLabel}
      searchPlaceholder={searchPlaceholder}
      emptyMessage="Không có lựa chọn nào khớp."
      options={[{ value: ALL, label: allLabel }, ...options]}
    />
  )
}

const toOptions = (items: VpnFilterOption[] | undefined) =>
  (items ?? []).map((o) => ({ value: String(o.id), label: o.name }))

/**
 * Phân quyền kết nối — ma trận nhân viên × máy chủ, bố cục y như trang quản trị webvpn (anh Được 07/12/2026: *"làm UI
 * lại"*): Mã NV · Họ tên · Công ty · Phòng ban, mỗi máy chủ một công tắc. Gạt = ghi ERP + chờ gửi sang webvpn (chấm
 * vàng); quyền thật trên app VPN đổi khi có chiều ERP gửi sang (phase 05 của kế hoạch duoc-CR-805).
 */
export function VpnAccessPage() {
  const { title, description } = getVpnSection('access')
  const navigate = useNavigate()
  const [search, setSearch] = useState('')
  const [companyId, setCompanyId] = useState(ALL)
  const [departmentId, setDepartmentId] = useState(ALL)
  const [serverId, setServerId] = useState(ALL)
  const [pageSize, setPageSize] = useState(20)
  const debounced = useDebouncedValue(search.trim())
  const [page, setPage] = usePageResetOnFilterChange([debounced, companyId, departmentId, serverId, pageSize])
  const { data, isLoading, isError, refetch } = useVpnAccessMatrix({
    page,
    page_size: pageSize,
    search: debounced || undefined,
    company_id: Number(companyId) || undefined,
    department_id: Number(departmentId) || undefined,
    server_id: Number(serverId) || undefined,
  })

  const servers = data?.servers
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
            <div className="min-w-0">
              <div className="truncate">{r.full_name}</div>
              {!r.matched && <div className="truncate text-xs text-amber-600 dark:text-amber-400">Chưa khớp nhân sự ERP</div>}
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
    [servers],
  )

  const filtered = Boolean(debounced) || companyId !== ALL || departmentId !== ALL || serverId !== ALL
  return (
    <PageContainer fill>
      <PageHeader title={title} description={description} />
      <DataTable
        fillHeight
        idColumn={false}
        columns={columns}
        rows={data?.items}
        getRowId={(r) => r.remote_user_id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage={filtered ? 'Không có nhân sự nào khớp bộ lọc.' : 'Chưa có nhân sự nào đồng bộ từ webvpn.'}
        storageKey="accounting.vpn-access"
        onRowClick={(r) => navigate(appRoutes.accounting.vpnPerson(r.remote_user_id))}
        getRowHref={(r) => appRoutes.accounting.vpnPerson(r.remote_user_id)}
        filtersActive={filtered}
        onResetFilters={() => {
          setSearch('')
          setCompanyId(ALL)
          setDepartmentId(ALL)
          setServerId(ALL)
        }}
        toolbar={
          <>
            <div className="relative w-72">
              <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" aria-hidden />
              <Input
                className="pl-9"
                placeholder="Tìm kiếm theo mã NV, họ tên..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <FilterSelect
              className="w-56"
              value={companyId}
              onChange={setCompanyId}
              allLabel="Tất cả Công ty"
              searchPlaceholder="Tìm công ty…"
              options={toOptions(data?.filters?.companies)}
            />
            <FilterSelect
              className="w-48"
              value={departmentId}
              onChange={setDepartmentId}
              allLabel="Tất cả Phòng ban"
              searchPlaceholder="Tìm phòng ban…"
              options={toOptions(data?.filters?.departments)}
            />
            <FilterSelect
              className="w-48"
              value={serverId}
              onChange={setServerId}
              allLabel="Tất cả Quyền VPN"
              searchPlaceholder="Tìm máy chủ…"
              options={(servers ?? []).map((s) => ({ value: String(s.id), label: `Có quyền ${s.name}` }))}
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
    </PageContainer>
  )
}
