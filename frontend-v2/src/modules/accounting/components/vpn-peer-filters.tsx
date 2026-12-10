import { Search } from 'lucide-react'

import { Input } from '@/shared/ui/input'
import { SearchSelect } from '@/shared/ui/search-select'
import {
  VPN_PEER_ANY,
  VPN_PEER_KIND_OPTIONS,
  VPN_PEER_STATUS_OPTIONS,
  type VpnPeerFilters as VpnPeerFilterValues,
} from '../utils/vpn-peer-filter'

interface FilterSelectProps {
  label: string
  value: string
  onChange: (value: string) => void
  options: { value: string; label: string }[]
  /** Giá trị "không lọc": bấm nút xóa trên ô thì về giá trị này. */
  allValue: string
  className?: string
}

/** Ô lọc có ô tìm bên trong (anh Được 07/12/2026: "chỗ này có search nữa nha") — dùng `SearchSelect` chung như màn Hoạt động. */
function FilterSelect({
  label,
  value,
  onChange,
  options,
  allValue,
  className = 'w-44',
}: FilterSelectProps) {
  return (
    <SearchSelect
      className={className}
      value={value}
      onChange={(next) => onChange(next || allValue)}
      clearable={value !== allValue}
      placeholder={label}
      searchPlaceholder={`Tìm ${label.toLowerCase()}…`}
      emptyMessage="Không có lựa chọn nào khớp."
      options={options}
    />
  )
}

interface VpnPeerFiltersProps {
  value: VpnPeerFilterValues
  onChange: (next: VpnPeerFilterValues) => void
  osOptions: string[]
  versionOptions: string[]
}

/**
 * Thanh lọc màn Thiết bị: ô tìm tên / tên máy / IP và ô Loại (y webvpn), thêm Trạng thái · OS · Version
 * (anh Được 07/12/2026: "có các bộ lọc đầy đủ nha"). Lọc ngay trên danh sách đã tải vì NetBird trả hết một lượt. Nút Xóa lọc là của
 * `DataTable` (trang truyền `onResetFilters`).
 */
export function VpnPeerFilters({
  value,
  onChange,
  osOptions,
  versionOptions,
}: VpnPeerFiltersProps) {
  const set = (patch: Partial<VpnPeerFilterValues>) => onChange({ ...value, ...patch })
  return (
    //  Fragment, KHÔNG bọc khung: ô tìm phải là con trực tiếp của thanh công cụ để nút Tải lại của bảng đứng cạnh nó.
    //  Khổ hẹp: bốn ô chọn xếp lưới 2 × 2 xuống cuối; từ `sm` khối lưới biến mất (`sm:contents`) và các ô đứng hàng
    //  ngang như cũ — cùng khuôn màn Quyền kết nối (duoc-CR-806).
    <>
      <div className="relative min-w-0 flex-1 sm:flex-none">
        <Search className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          className="w-full pl-8 sm:w-64"
          value={value.search}
          onChange={(e) => set({ search: e.target.value })}
          placeholder="Tìm tên, tên máy, IP..."
          aria-label="Tìm thiết bị"
        />
      </div>
      <div className="grid w-full grid-cols-2 gap-2 max-sm:order-last sm:contents">
        <FilterSelect
          label="Loại máy"
          className="w-full sm:w-36"
          allValue="all"
          value={value.kind}
          onChange={(kind) => set({ kind: kind as VpnPeerFilterValues['kind'] })}
          options={VPN_PEER_KIND_OPTIONS}
        />
        <FilterSelect
          label="Trạng thái"
          className="w-full sm:w-44"
          allValue="all"
          value={value.status}
          onChange={(status) => set({ status: status as VpnPeerFilterValues['status'] })}
          options={VPN_PEER_STATUS_OPTIONS}
        />
        <FilterSelect
          label="Hệ điều hành"
          className="w-full sm:w-44"
          allValue={VPN_PEER_ANY}
          value={value.os}
          onChange={(os) => set({ os })}
          options={[
            { value: VPN_PEER_ANY, label: 'Mọi OS' },
            ...osOptions.map((o) => ({ value: o, label: o })),
          ]}
        />
        <FilterSelect
          label="Phiên bản app"
          className="w-full sm:w-44"
          allValue={VPN_PEER_ANY}
          value={value.version}
          onChange={(version) => set({ version })}
          options={[
            { value: VPN_PEER_ANY, label: 'Mọi version' },
            ...versionOptions.map((v) => ({ value: v, label: v })),
          ]}
        />
      </div>
    </>
  )
}
