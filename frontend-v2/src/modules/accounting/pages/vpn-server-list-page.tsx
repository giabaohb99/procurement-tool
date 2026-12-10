import { Plus, Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { VPN_ACTIVE_STATUS, VPN_ACTIVE_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { VpnServerCard } from '../components/vpn-server-card'
import { VpnFilterSelect } from '../components/vpn-filter-select'
import { VpnServerFormDialog } from '../components/vpn-server-form-dialog'
import { VpnServerRowActions } from '../components/vpn-server-row-actions'
import { getVpnSection } from '../config/vpn-sections'
import { useVpnServers } from '../hooks/use-vpn'
import { useVpnActionGate } from '../hooks/use-vpn-admin'
import type { VpnServer } from '../types/vpn'
import { getVpnServerAddress } from '../utils/vpn-server-address'
import {
  EMPTY_VPN_SERVER_FILTERS,
  VPN_PEER_FILTER,
  type VpnServerFilters,
  filterVpnServers,
  getVpnScopeFilterOptions,
  hasVpnServerFilters,
} from '../utils/vpn-server-filter'

/** Lựa chọn của ô Thiết bị. */
const PEER_OPTIONS = [
  { value: VPN_PEER_FILTER.LINKED, label: 'Đã liên kết thiết bị' },
  { value: VPN_PEER_FILTER.UNLINKED, label: 'Chưa gắn thiết bị' },
]

/**
 * Máy chủ kế toán — bố cục theo trang quản trị webvpn (Tên · Địa chỉ · Trạng thái · Thiết bị), thêm phạm vi truy cập và
 * số người có quyền để khỏi phải sang ma trận đếm (duoc-CR-805). Danh mục nhỏ nên không phân trang.
 * Người có quyền thêm / sửa / xóa máy chủ — mỗi thao tác gửi đồng bộ sang webvpn, bản gương đổi theo sau vài giây.
 * Bấm một dòng mở trang chi tiết (như webvpn): sửa thông tin, thiết bị, phạm vi, tên miền đều làm ở đó; hộp thoại chỉ
 * còn dùng để THÊM máy chủ.
 * Bộ lọc (duoc-CR-806, anh Được: "làm các bộ lọc chi tiết"): tìm kiếm · Trạng thái · Thiết bị · Phạm vi — lọc tại trình
 * duyệt bằng `filterVpnServers`.
 * Màn hẹp (< 768px) bày THẺ `VpnServerCard` thay bảng, trang dài tự nhiên theo nội dung thay vì khung cuộn nhỏ cố định
 * (duoc-CR-806).
 */
export function VpnServerListPage() {
  const { title, description } = getVpnSection('servers')
  const { data, isLoading, isError, refetch } = useVpnServers()
  const create = useVpnActionGate('vpn_server', 'create')
  const navigate = useNavigate()
  const [creating, setCreating] = useState(false)
  const [filters, setFilters] = useState<VpnServerFilters>(EMPTY_VPN_SERVER_FILTERS)
  const setFilter = (key: keyof VpnServerFilters) => (value: string) =>
    setFilters((f) => ({ ...f, [key]: value }))
  //  Lọc ngay tại trình duyệt (danh mục nhỏ, API trả đủ dòng); ô tìm hoãn một nhịp để gõ không giật.
  const debouncedSearch = useDebouncedValue(filters.search)
  const filtered = hasVpnServerFilters({ ...filters, search: debouncedSearch })
  const rows = useMemo(
    () => (data ? filterVpnServers(data, { ...filters, search: debouncedSearch }) : undefined),
    [data, filters, debouncedSearch],
  )
  const scopeOptions = useMemo(() => getVpnScopeFilterOptions(data ?? []), [data])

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
        cell: (s) => (
          <span className="text-muted-foreground tabular-nums">{getVpnServerAddress(s)}</span>
        ),
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 130,
        cell: (s) => (
          <Badge variant={s.status === VPN_ACTIVE_STATUS_CODE.ACTIVE ? 'default' : 'secondary'}>
            {s.status_label}
          </Badge>
        ),
      },
      {
        key: 'peer',
        header: 'Thiết bị',
        width: 140,
        cell: (s) =>
          s.has_peer ? (
            <Badge variant="outline">Đã liên kết</Badge>
          ) : (
            <span className="text-muted-foreground">Chưa gắn</span>
          ),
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
      {
        key: 'allowed_count',
        header: 'Người có quyền',
        width: 140,
        align: 'right',
        cell: (s) => s.allowed_count,
      },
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
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title={title}
        description={description ? <span className="max-md:hidden">{description}</span> : undefined}
        actions={
          create.visible && (
            <span title={create.hint} className="max-md:w-full">
              <Button
                type="button"
                className="max-md:w-full"
                disabled={create.disabled}
                onClick={() => setCreating(true)}
              >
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
        rows={rows}
        getRowId={(s) => s.id}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => refetch()}
        emptyMessage={filtered ? 'Không có máy chủ nào khớp bộ lọc.' : 'Chưa có máy chủ nào.'}
        filtersActive={filtered}
        onResetFilters={() => setFilters(EMPTY_VPN_SERVER_FILTERS)}
        toolbar={
          <>
            <div className="relative min-w-0 flex-1 sm:w-72 sm:flex-none">
              <Search
                className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground"
                aria-hidden
              />
              <Input
                className="pl-9"
                placeholder="Tìm tên, địa chỉ, tên miền…"
                value={filters.search}
                onChange={(e) => setFilter('search')(e.target.value)}
              />
            </div>
            {/*  Khổ hẹp: lưới 2 cột (Trạng thái | Thiết bị, Phạm vi cả hàng) xuống cuối để nút Tải lại đứng cạnh ô tìm; từ
                 `sm` khối bọc biến mất (`sm:contents`) và các ô đứng hàng ngang — cùng khuôn màn Quyền kết nối. */}
            <div className="grid w-full grid-cols-2 gap-2 max-sm:order-last sm:contents">
              <VpnFilterSelect
                className="w-full sm:w-44"
                value={filters.status}
                onChange={setFilter('status')}
                allLabel="Tất cả trạng thái"
                searchPlaceholder="Tìm trạng thái…"
                options={VPN_ACTIVE_STATUS.map((o) => ({ value: o.value, label: o.label }))}
              />
              <VpnFilterSelect
                className="w-full sm:w-48"
                value={filters.peer}
                onChange={setFilter('peer')}
                allLabel="Tất cả thiết bị"
                searchPlaceholder="Tìm…"
                options={PEER_OPTIONS}
              />
              <VpnFilterSelect
                className="col-span-2 w-full sm:w-64"
                value={filters.scope}
                onChange={setFilter('scope')}
                allLabel="Tất cả phạm vi"
                searchPlaceholder="Tìm công ty, phòng ban…"
                options={scopeOptions}
              />
            </div>
          </>
        }
        storageKey="accounting.vpn-servers"
        onRowClick={(s) => navigate(appRoutes.accounting.vpnServer(s.id))}
        getRowHref={(s) => appRoutes.accounting.vpnServer(s.id)}
        mobileCard={(s: VpnServer) => <VpnServerCard server={s} />}
      />
      {creating && <VpnServerFormDialog onClose={() => setCreating(false)} />}
    </PageContainer>
  )
}
