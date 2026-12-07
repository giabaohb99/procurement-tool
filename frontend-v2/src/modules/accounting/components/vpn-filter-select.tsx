import { SearchSelect } from '@/shared/ui/search-select'
import { VPN_FILTER_ALL } from '../utils/vpn-filter-options'

interface VpnFilterSelectProps {
  value: string
  onChange: (value: string) => void
  allLabel: string
  searchPlaceholder: string
  options: { value: string; label: string }[]
  className?: string
}

/**
 * Ô lọc có ô tìm bên trong (anh Được 07/12/2026) — dùng lại `SearchSelect` chung. Dòng đầu "Tất cả …" để bỏ lọc;
 * nút xóa trên ô cũng về "Tất cả". Dùng ở màn Quyền kết nối và màn Hoạt động.
 */
export function VpnFilterSelect({ value, onChange, allLabel, searchPlaceholder, options, className }: VpnFilterSelectProps) {
  return (
    <SearchSelect
      className={className}
      value={value}
      onChange={(next) => onChange(next || VPN_FILTER_ALL)}
      clearable={value !== VPN_FILTER_ALL}
      placeholder={allLabel}
      searchPlaceholder={searchPlaceholder}
      emptyMessage="Không có lựa chọn nào khớp."
      options={[{ value: VPN_FILTER_ALL, label: allLabel }, ...options]}
    />
  )
}
