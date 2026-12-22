import { X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { STOCK_CONDITION, STOCK_DOC_TYPE } from '@/shared/constants/statuses'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { Input } from '@/shared/ui/input'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Switch } from '@/shared/ui/switch'
import { cn } from '@/shared/utils/cn'
import {
  useProductBrands,
  useStockCompanies,
  useStockProductById,
  useStockProductSearch,
  useStockReasons,
  useStockWarehouses,
  useSupplierById,
  useSupplierSearch,
} from '../hooks/use-stock-catalog'
import { useItemGroupOptions } from '../hooks/use-inventory-catalog'
import type { StockReportFilterSpec } from '../types/stock-report'
import { buildReportGroupChoices } from '../utils/item-role'
import { pickFilterSites, pickTotalWarehouses } from '../utils/site-filter'
import { NO_BRAND_LABEL } from '../utils/stock-brand'
import { BOOL_OFF, BOOL_ON } from '../utils/stock-report-params'
import { SiteFilterSelect } from './site-filter-select'

/**
 * Mốc *tất cả* của ô chọn (Radix không nhận mục có giá trị rỗng). Đổi ra chuỗi rỗng trước khi ghi đường dẫn; KHÔNG dùng `0`
 * vì `0` ở ô thương hiệu là *Chưa có thương hiệu*, một giá trị lọc thật.
 */
const ALL = '__all'

const SELECT_CLASS = 'h-9 w-full text-xs md:w-44'

interface StockReportFilterBarProps {
  filters: readonly StockReportFilterSpec[]
  values: Record<string, string>
  /** Ghi một hay nhiều ô trong một lượt (ô khoảng ngày ghi hai đầu cùng lúc). */
  onChange: (changes: Record<string, string>) => void
}

/**
 * Dựng ô lọc của một báo cáo kho theo bộ ô máy chủ trả về (`filters`). Cặp `date_from` / `date_to` thành một ô khoảng
 * ngày; ô danh mục (kho, công ty, nhà cung cấp) tự ẩn khi người xem thiếu quyền đọc danh mục đó, để khỏi gọi rồi ăn 403.
 */
export function StockReportFilterBar({ filters, values, onChange }: StockReportFilterBarProps) {
  const dateFrom = filters.find((spec) => spec.type === 'date_from')
  const dateTo = filters.find((spec) => spec.type === 'date_to')
  const pairDates = Boolean(dateFrom && dateTo)

  return (
    <>
      {pairDates && dateFrom && dateTo && (
        <DateRangePicker
          from={values[dateFrom.key] ?? ''}
          to={values[dateTo.key] ?? ''}
          placeholder={dateFrom.required ? 'Chọn khoảng ngày (bắt buộc)' : 'Khoảng ngày'}
          className="w-full md:w-auto"
          onChange={(from, to) => onChange({ [dateFrom.key]: from, [dateTo.key]: to })}
        />
      )}
      {filters.map((spec) => {
        if (pairDates && (spec.type === 'date_from' || spec.type === 'date_to')) return null
        return (
          <FilterControl
            key={spec.key}
            spec={spec}
            value={values[spec.key] ?? ''}
            itemRole={values.item_role ?? ''}
            onChange={(value) => onChange({ [spec.key]: value })}
          />
        )
      })}
    </>
  )
}

interface FilterControlProps {
  spec: StockReportFilterSpec
  value: string
  onChange: (value: string) => void
}

/** `itemRole`: ô *Loại mã* cùng báo cáo, thu hẹp danh sách của ô *Phân loại hàng*; báo cáo không có ô đó thì rỗng. */
function FilterControl({ spec, value, onChange, itemRole }: FilterControlProps & { itemRole: string }) {
  switch (spec.type) {
    case 'date_from':
    case 'date_to':
      return (
        <DatePicker
          value={value}
          onChange={onChange}
          size="sm"
          placeholder={spec.label}
          className="w-full md:w-40"
          clearable={!spec.required}
        />
      )
    case 'warehouse_group':
      return <WarehouseFilter spec={spec} value={value} onChange={onChange} groupsOnly />
    case 'warehouse':
      return <WarehouseFilter spec={spec} value={value} onChange={onChange} />
    case 'company':
      return <CompanyFilter spec={spec} value={value} onChange={onChange} />
    case 'brand':
      return <BrandFilter spec={spec} value={value} onChange={onChange} />
    case 'product':
      return <ProductFilter spec={spec} value={value} onChange={onChange} />
    case 'supplier':
      return <SupplierFilter spec={spec} value={value} onChange={onChange} />
    case 'reason':
      return <ReasonFilter spec={spec} value={value} onChange={onChange} />
    case 'condition':
      return (
        <OptionSelect
          spec={spec}
          value={value}
          onChange={onChange}
          options={STOCK_CONDITION.map((o) => ({ value: o.value, label: o.label }))}
          allLabel="Mọi tình trạng hàng"
        />
      )
    case 'doc_type':
      return (
        <OptionSelect
          spec={spec}
          value={value}
          onChange={onChange}
          options={STOCK_DOC_TYPE.map((o) => ({ value: o.value, label: o.label }))}
          allLabel="Mọi loại phiếu"
        />
      )
    case 'select':
      return (
        <OptionSelect
          spec={spec}
          value={value}
          onChange={onChange}
          options={(spec.options ?? []).map((o) => ({ value: String(o.value), label: o.label }))}
          allLabel={`${spec.label}: tất cả`}
        />
      )
    case 'bool':
      return (
        <label className="flex h-9 items-center gap-2 text-xs">
          <Switch
            checked={value === BOOL_ON}
            onCheckedChange={(on) => onChange(on ? BOOL_ON : BOOL_OFF)}
            aria-label={spec.label}
          />
          {spec.label}
        </label>
      )
    case 'item_group':
      return <ItemGroupFilter spec={spec} value={value} onChange={onChange} itemRole={itemRole} />
    case 'number':
      return <TextFilter spec={spec} value={value} onChange={onChange} numeric />
    default:
      //  `text` và loại máy chủ thêm sau mà giao diện chưa biết: ô gõ chữ.
      return <TextFilter spec={spec} value={value} onChange={onChange} />
  }
}

interface OptionSelectProps extends FilterControlProps {
  options: { value: string; label: string }[]
  allLabel: string
}

/** Ô có mục *Tất cả*: không bắt buộc và máy chủ không đặt sẵn giá trị. */
function canClear(spec: StockReportFilterSpec): boolean {
  return !spec.required && (spec.default === undefined || spec.default === null)
}

/**
 * Ô chọn một trong danh sách cố định. Ô bắt buộc hoặc có mặc định không có mục *tất cả*: máy chủ coi ô trống là dùng mặc
 * định, nên mục đó không bao giờ ra được *tất cả* thật.
 */
function OptionSelect({ spec, value, onChange, options, allLabel }: OptionSelectProps) {
  const known = !value || options.some((option) => option.value === value)
  const offerAll = canClear(spec)
  return (
    //  Ô bắt buộc còn trống: giá trị rỗng để hiện chữ gợi ý *(bắt buộc)*, không để ô trắng trơn.
    <Select value={value || (offerAll ? ALL : '')} onValueChange={(next) => onChange(next === ALL ? '' : next)}>
      <SelectTrigger className={cn(SELECT_CLASS, 'md:w-auto md:max-w-72 md:min-w-44')} aria-label={spec.label} title={spec.label}>
        <SelectValue placeholder={spec.required ? `${spec.label} (bắt buộc)` : spec.label} />
      </SelectTrigger>
      <SelectContent>
        {offerAll && <SelectItem value={ALL}>{allLabel}</SelectItem>}
        {options.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
        {/* Giá trị trên đường dẫn không có trong danh sách (danh mục chưa tải, link cũ): vẫn hiện để không nuốt mất. */}
        {!known && <SelectItem value={value}>{`${spec.label} #${value}`}</SelectItem>}
      </SelectContent>
    </Select>
  )
}

/**
 * Kho: mỗi kho vật lý một dòng, chọn là gồm mọi ngăn (máy chủ cộng). Kiểu `warehouse_group` chỉ nhận kho gom ngăn; ô bắt buộc của
 * kiểu này (KB13) chọn được cả Kho tổng. Cần `warehouse.read`.
 */
function WarehouseFilter({ spec, value, onChange, groupsOnly = false }: FilterControlProps & { groupsOnly?: boolean }) {
  const { can } = usePermission()
  const canRead = can('warehouse', 'read')
  const { data } = useStockWarehouses({ enabled: canRead })
  if (!canRead) return <LockedIdFilter label="Kho" value={value} onChange={onChange} />
  const all = data?.items ?? []
  const sites = pickFilterSites(all).filter((w) => !groupsOnly || w.is_group)
  const offerAll = canClear(spec)
  return (
    <SiteFilterSelect
      sites={sites}
      all={all}
      value={value || (offerAll ? ALL : '')}
      onChange={(next) => onChange(next === ALL ? '' : next)}
      allOption={offerAll ? { value: ALL, label: 'Mọi kho' } : undefined}
      leading={spec.required ? pickTotalWarehouses(all).map((w) => ({ value: String(w.id), label: w.name, hint: w.code })) : []}
      ariaLabel={spec.label}
      placeholder={spec.required ? `${spec.label} (bắt buộc)` : spec.label}
      className={spec.required ? 'md:w-64' : undefined}
    />
  )
}

function CompanyFilter({ spec, value, onChange }: FilterControlProps) {
  const { can } = usePermission()
  const canRead = can('company', 'read')
  const { data } = useStockCompanies({ enabled: canRead })
  if (!canRead) return <LockedIdFilter label="Công ty" value={value} onChange={onChange} />
  const options = (data?.items ?? []).map((c) => ({ value: String(c.id), label: c.short_name || c.name }))
  return <OptionSelect spec={spec} value={value} onChange={onChange} options={options} allLabel="Mọi công ty" />
}

/** Thương hiệu hàng hóa, có mục *Chưa có thương hiệu* (`0`). Danh sách thương hiệu cần `product.read`; thiếu thì còn mục đó. */
function BrandFilter({ spec, value, onChange }: FilterControlProps) {
  const { can } = usePermission()
  const { data } = useProductBrands({ enabled: can('product', 'read') })
  const options = [
    { value: '0', label: NO_BRAND_LABEL },
    ...(data?.items ?? []).map((b) => ({ value: String(b.id), label: b.name })),
  ]
  return <OptionSelect spec={spec} value={value} onChange={onChange} options={options} allLabel="Mọi thương hiệu" />
}

/**
 * Phân loại hàng: chọn trong danh mục, cùng danh sách và luật ẩn với Kho tổng, Tồn kho. Giá trị vẫn là TÊN như lúc còn gõ chữ, nên
 * đường dẫn cũ vẫn mở được. Không đọc được danh mục (thiếu `item_group.read`, lỗi mạng) thì lùi về ô gõ chữ để vẫn lọc được.
 */
function ItemGroupFilter({ spec, value, onChange, itemRole }: FilterControlProps & { itemRole: string }) {
  const { can } = usePermission()
  const canRead = can('item_group', 'read')
  const { data, isError } = useItemGroupOptions({ enabled: canRead })
  if (!canRead || isError) return <TextFilter spec={spec} value={value} onChange={onChange} />
  const { names, current } = buildReportGroupChoices(
    (data?.items ?? []).map((group) => group.name),
    itemRole,
    value,
  )
  return (
    <OptionSelect
      spec={spec}
      value={current}
      onChange={onChange}
      options={names.map((name) => ({ value: name, label: name }))}
      allLabel={`${spec.label}: Tất cả`}
    />
  )
}

function ReasonFilter({ spec, value, onChange }: FilterControlProps) {
  const { data } = useStockReasons()
  const options = (data?.items ?? []).map((r) => ({ value: String(r.id), label: r.name }))
  return <OptionSelect spec={spec} value={value} onChange={onChange} options={options} allLabel="Mọi loại nhập xuất" />
}

/** Mã hàng: tìm tại máy chủ (hàng nghìn mã); mã đang chọn đến từ đường dẫn thì đọc riêng để hiện tên. */
function ProductFilter({ spec, value, onChange }: FilterControlProps) {
  const { can } = usePermission()
  const canRead = can('product', 'read')
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const selectedId = /^\d+$/.test(value) && Number(value) > 0 ? Number(value) : null
  const { data } = useStockProductSearch(debounced, { enabled: canRead })
  const { data: current } = useStockProductById(selectedId, { enabled: canRead })
  const options: SearchSelectOption[] = (data?.items ?? []).map((p) => ({ value: String(p.id), label: p.code, hint: p.name }))
  if (selectedId && !options.some((o) => o.value === value)) {
    options.push({ value, label: current?.code ?? `Mã #${value}`, hint: current?.name })
  }
  return (
    <SearchSelect
      value={selectedId ? value : ''}
      onChange={onChange}
      options={options}
      placeholder={canRead ? `Mọi ${spec.label.toLowerCase()}` : spec.label}
      clearable
      disabled={!canRead && !selectedId}
      onSearchChange={setKeyword}
      ariaLabel={spec.label}
      className="w-full md:w-52"
      size="sm"
    />
  )
}

/** Nhà cung cấp, nơi gia công: tìm tại máy chủ theo tên; cần `supplier.read`. */
function SupplierFilter({ spec, value, onChange }: FilterControlProps) {
  const { can } = usePermission()
  const canRead = can('supplier', 'read')
  const [keyword, setKeyword] = useState('')
  const debounced = useDebouncedValue(keyword)
  const selectedId = /^\d+$/.test(value) && Number(value) > 0 ? Number(value) : null
  const { data } = useSupplierSearch(debounced, { enabled: canRead })
  const { data: current } = useSupplierById(selectedId, { enabled: canRead })
  if (!canRead) return <LockedIdFilter label="Nhà cung cấp" value={value} onChange={onChange} />
  const options: SearchSelectOption[] = (data?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))
  if (selectedId && !options.some((o) => o.value === value)) options.push({ value, label: current?.name ?? `#${value}` })
  return (
    <SearchSelect
      value={selectedId ? value : ''}
      onChange={onChange}
      options={options}
      placeholder={`Mọi ${spec.label.toLowerCase()}`}
      clearable
      onSearchChange={setKeyword}
      ariaLabel={spec.label}
      className="w-full md:w-64"
      size="sm"
    />
  )
}

/**
 * Ô danh mục mà người xem thiếu quyền đọc danh mục (không có tên để bày): ẩn hẳn, trừ khi đường dẫn đã mang giá trị (link
 * người khác gửi, bấm từ màn Tồn kho). Lúc đó hiện ô chỉ đọc *Kho #id* kèm nút bỏ, để người xem biết bảng đang bị thu hẹp
 * và gỡ được mà không phải sửa đường dẫn tay.
 */
function LockedIdFilter({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  if (!value) return null
  return (
    <span className="inline-flex h-9 items-center gap-1 rounded-md border bg-muted/50 pr-1 pl-3 text-xs">
      {`${label} #${value}`}
      <Button
        type="button"
        variant="ghost"
        size="icon"
        className="size-7"
        aria-label={`Bỏ lọc ${label.toLowerCase()}`}
        onClick={() => onChange('')}
      >
        <X className="size-3.5" />
      </Button>
    </span>
  )
}

/**
 * Ô gõ chữ / số: giữ chữ tại chỗ, ghi đường dẫn sau khi ngừng gõ (mỗi phím một lần ghi thì bảng gọi máy chủ liên tục).
 * Đường dẫn đổi từ ngoài (nút *Xóa lọc*, nút lùi) thì ô theo, trừ khi đó là chính lần ghi của ô.
 */
function TextFilter({ spec, value, onChange, numeric = false }: FilterControlProps & { numeric?: boolean }) {
  const [text, setText] = useState(value)
  const debounced = useDebouncedValue(text)
  const lastCommitted = useRef(value)

  //  So với chữ ĐÃ HOÃN để phân biệt ai ghi đường dẫn (cùng cách `useUrlSearchParam`): không thì lúc gõ nhanh, nhịp ghi của
  //  ký tự trước nhảy ngược vào ô và nuốt ký tự vừa gõ.
  if (useHasChanged(value) && value !== debounced) setText(value)

  useEffect(() => {
    if (lastCommitted.current === debounced) return
    lastCommitted.current = debounced
    onChange(debounced)
  }, [debounced, onChange])

  return (
    <Input
      value={text}
      inputMode={numeric ? 'numeric' : undefined}
      placeholder={spec.label}
      aria-label={spec.label}
      title={spec.label}
      className={cn('h-9 w-full text-xs', numeric ? 'md:w-48' : 'md:w-44')}
      onChange={(event) => setText(numeric ? event.target.value.replace(/[^\d-]/g, '') : event.target.value)}
      onKeyDown={(event) => {
        if (event.key === 'Enter') event.preventDefault()
      }}
    />
  )
}
