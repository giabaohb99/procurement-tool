import { Search } from 'lucide-react'
import { useMemo, type ReactNode } from 'react'

import { PRODUCTION_LINE_STAGE } from '@/shared/constants/statuses'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Switch } from '@/shared/ui/switch'
import type { BoardFilters } from '../hooks/use-board-filters'
import { useCoordinatorOptions } from '../hooks/use-production-orders'
import { useSupplierOptions } from '../hooks/use-supplier-options'
import { ALL } from '../utils/production-board'

interface BoardFilterBarProps {
  filters: BoardFilters
  /** Chữ mờ của ô tìm. */
  searchPlaceholder: string
  /** Ô lọc riêng của bảng (trạng thái lần / nhập kho, khoảng ngày) — đứng sau ô Trạng thái dòng. */
  children?: ReactNode
  /** id gắn cho công tắc "Việc của tôi" — mỗi màn một id để nhãn trỏ đúng. */
  mineId: string
}

/**
 * Thanh lọc chung của ba bảng theo dõi (khuôn `docs/ui/table.md` §3): tìm kiếm → NCC → chuyên viên điều phối → trạng thái dòng →
 * ô riêng của bảng → công tắc *Việc của tôi*. NCC và chuyên viên là danh mục động nên dùng ô chọn CÓ TÌM (sổ `/ui` UX-03); trạng
 * thái dòng là bộ mã cố định ngắn nên dùng `Select` trơn.
 */
export function BoardFilterBar({ filters, searchPlaceholder, children, mineId }: BoardFilterBarProps) {
  const { options: supplierOptions, isLoading: suppliersLoading } = useSupplierOptions()
  const { data: people, isLoading: peopleLoading } = useCoordinatorOptions()
  //  Mã trạng thái lạ trên URL (đường dẫn cũ) thì ô hiện "Tất cả" — đúng như tham số API đã bỏ giá trị đó.
  const stageValue = PRODUCTION_LINE_STAGE.some((o) => o.value === filters.stage) ? filters.stage : ALL
  const peopleOptions = useMemo<SearchSelectOption[]>(
    () => (people ?? []).map((p) => ({ value: String(p.id), label: p.name || p.code, hint: p.code })),
    [people],
  )

  return (
    <>
      <div className="relative w-full max-w-xs">
        <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          className="h-9 pl-9 text-xs"
          placeholder={searchPlaceholder}
          aria-label="Tìm kiếm"
          value={filters.keyword}
          onChange={(e) => filters.setKeyword(e.target.value)}
        />
      </div>
      <SearchSelect
        className="h-9 w-48 text-xs"
        ariaLabel="Lọc theo NCC gia công"
        clearable
        value={filters.supplier}
        options={supplierOptions}
        placeholder={suppliersLoading ? 'Đang tải…' : 'Tất cả NCC'}
        searchPlaceholder="Tìm mã hoặc tên NCC…"
        emptyMessage="Không có NCC khớp"
        onChange={filters.setSupplier}
      />
      <SearchSelect
        className="h-9 w-48 text-xs"
        ariaLabel="Lọc theo chuyên viên điều phối"
        clearable
        value={filters.coordinator}
        options={peopleOptions}
        placeholder={peopleLoading ? 'Đang tải…' : 'Tất cả chuyên viên'}
        searchPlaceholder="Tìm tên hoặc mã nhân viên…"
        emptyMessage="Không có nhân sự khớp"
        onChange={filters.setCoordinator}
      />
      <Select value={stageValue} onValueChange={filters.setStage}>
        <SelectTrigger className="h-9 w-44 text-xs" aria-label="Lọc theo trạng thái dòng">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Tất cả trạng thái dòng</SelectItem>
          {PRODUCTION_LINE_STAGE.map((o) => (
            <SelectItem key={o.value} value={o.value}>
              {o.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      {children}
      <div className="flex items-center gap-2">
        <Switch id={mineId} checked={filters.mine} onCheckedChange={filters.setMine} />
        <Label htmlFor={mineId} className="text-xs font-normal whitespace-nowrap">
          Việc của tôi
        </Label>
      </div>
    </>
  )
}
