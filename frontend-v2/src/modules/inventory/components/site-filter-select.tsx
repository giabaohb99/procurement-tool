import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import { buildSiteFilterOptions, type SiteFilterWarehouse } from '../utils/site-filter'

interface SiteFilterSelectProps {
  /** Kho chọn được, mỗi kho vật lý một dòng. */
  sites: readonly SiteFilterWarehouse[]
  /** Cả danh mục kho, để đọc tên ngăn khi đường dẫn cũ giữ id ngăn. Bỏ trống thì dùng `sites`. */
  all?: readonly SiteFilterWarehouse[]
  value: string
  onChange: (value: string) => void
  /** Giá trị và chữ của mục *Mọi kho*; bỏ trống khi ô bắt buộc chọn. */
  allOption?: { value: string; label: string }
  /** Mục đứng trước các nhóm (Kho tổng ở báo cáo bắt buộc chọn). */
  leading?: SearchSelectOption[]
  ariaLabel: string
  placeholder?: string
  className?: string
}

/** Ô lọc Kho dùng chung mọi màn trong phân hệ Kho: chỉ kho vật lý, chia nhóm theo loại, gõ tìm được theo tên, mã, tên cũ. */
export function SiteFilterSelect({
  sites,
  all,
  value,
  onChange,
  allOption,
  leading = [],
  ariaLabel,
  placeholder = 'Chọn kho',
  className,
}: SiteFilterSelectProps) {
  const pinned = [...(allOption ? [allOption] : []), ...leading]
  const picked = pinned.some((option) => option.value === value) ? '' : value
  return (
    <SearchSelect
      value={value}
      onChange={onChange}
      options={[...pinned, ...buildSiteFilterOptions(sites, picked, all)]}
      placeholder={placeholder}
      searchPlaceholder="Tìm tên kho, mã kho…"
      emptyMessage="Không tìm thấy kho nào."
      ariaLabel={ariaLabel}
      className={cn('h-9 w-full text-xs md:w-44', className)}
    />
  )
}
