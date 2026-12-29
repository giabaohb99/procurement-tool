import { usePermission } from '@/core/authorization/use-permission'
import { BOM_PURPOSE, BOM_STATUS, BOM_STATUS_CODE, ITEM_ROLE, ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { QuickFilterField } from '@/shared/ui/quick-filter-sheet'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { ALL, BOM_LIST_KEYS as K, type BomListFilterValues } from '../hooks/use-bom-list-filters'
import { BomPlaceSelect } from './bom-place-select'

type SetFilter = (patch: Record<string, string | null>) => void

interface FieldsProps {
  values: BomListFilterValues
  setFilter: SetFilter
  /** Trong tờ trượt khổ điện thoại: mỗi ô có nhãn riêng ở trên và trải hết bề ngang. */
  stacked?: boolean
}

const orNull = (v: string) => (v === ALL ? null : v)

/** Ô chọn trên thanh công cụ: cao 36px, chữ 13px, cùng kiểu viền; đang lọc thì viền và nền mang màu chính để liếc qua là thấy. */
export const FIELD = 'h-9 text-[13px]'
export const ON_FIELD = 'border-primary bg-primary/5 font-medium text-primary dark:bg-primary/10'

/** Một ô chọn một giá trị: `all` là chưa lọc. Có nhãn khi xếp dọc (tờ trượt), còn trên thanh công cụ ô tự giải nghĩa bằng chữ đang chọn. */
export function FilterPick({ label, value, onChange, options, stacked, width = 'md:w-44' }: {
  label: string; value: string; onChange: (v: string) => void; options: { value: string; label: string }[]; stacked?: boolean; width?: string
}) {
  const on = value !== ALL
  const select = (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className={cn(stacked ? 'w-full' : cn(FIELD, `w-full ${width}`, on && ON_FIELD))}><SelectValue /></SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL}>{`${label}: tất cả`}</SelectItem>
        {options.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
      </SelectContent>
    </Select>
  )
  return stacked ? <QuickFilterField label={label}>{select}</QuickFilterField> : select
}

/** Bỏ *Chờ duyệt*: không còn đường nào đưa bản vào trạng thái đó (duoc-CR-929). */
const STATUS_CHOICES = BOM_STATUS.filter((o) => Number(o.value) !== BOM_STATUS_CODE.PENDING)
const YES_NO = (yes: string, no: string) => [{ value: 'true', label: yes }, { value: 'false', label: no }]

/** Định mức của các loại mã này là công thức: thiếu `bom_formula.read` thì máy chủ không trả, nên ô lọc cũng không mời chọn (duoc-CR-931). */
const FORMULA_ROLES: readonly number[] = [ITEM_ROLE_CODE.MATERIAL, ITEM_ROLE_CODE.SEMI_FINISHED]

/**
 * Nhóm lọc thường dùng: trạng thái (chọn nhiều, bấm để bật tắt), nơi làm, mục đích, bản mặc định.
 * Ô *Làm tại* gõ để tìm nơi gia công tại máy chủ (`BomPlaceSelect`), không bị giới hạn 50 nơi đầu.
 */
export function BomBasicFilters({ values, setFilter, stacked }: FieldsProps) {
  const toggle = (v: string) => {
    const next = values.statuses.includes(v) ? values.statuses.filter((s) => s !== v) : [...values.statuses, v]
    setFilter({ [K.status]: next.length ? next.join(',') : null })
  }
  const chips = stacked ? (
    <div className="flex flex-wrap gap-1.5" role="group" aria-label="Trạng thái">
      {STATUS_CHOICES.map((o) => {
        const on = values.statuses.includes(o.value)
        return (
          <Button key={o.value} type="button" size="sm" variant={on ? 'default' : 'outline'} aria-pressed={on} className="h-8 px-2.5 text-xs" onClick={() => toggle(o.value)}>
            {o.label}
          </Button>
        )
      })}
    </div>
  ) : (
    <div role="group" aria-label="Trạng thái" className="flex h-9 max-w-full shrink-0 items-center overflow-x-auto rounded-md border border-input bg-background shadow-xs dark:bg-input/30">
      {STATUS_CHOICES.map((o, i) => {
        const on = values.statuses.includes(o.value)
        return (
          <button key={o.value} type="button" aria-pressed={on} onClick={() => toggle(o.value)}
            className={cn('h-full shrink-0 px-3 text-[13px] whitespace-nowrap transition-colors outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50', i > 0 && 'border-l border-input',
              on ? 'bg-primary/10 font-medium text-primary dark:bg-primary/20' : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground')}>
            {o.label}
          </button>
        )
      })}
    </div>
  )
  return (
    <>
      {stacked ? <QuickFilterField label="Trạng thái">{chips}</QuickFilterField> : chips}
      {stacked ? (
        <QuickFilterField label="Làm tại"><BomPlaceSelect stacked value={values.processor} allValue={ALL} allLabel="Làm tại: tất cả" onChange={(v) => setFilter({ [K.processor]: orNull(v) })} /></QuickFilterField>
      ) : (
        <BomPlaceSelect value={values.processor} allValue={ALL} allLabel="Làm tại: tất cả" className={cn(FIELD, 'px-3 md:w-52', values.processor !== ALL && ON_FIELD)} onChange={(v) => setFilter({ [K.processor]: orNull(v) })} />
      )}
      <FilterPick stacked={stacked} label="Mục đích" value={values.purpose} onChange={(v) => setFilter({ [K.purpose]: orNull(v) })} options={[...BOM_PURPOSE]} width="md:w-44" />
      <FilterPick stacked={stacked} label="Bản mặc định" value={values.isDefault} onChange={(v) => setFilter({ [K.isDefault]: orNull(v) })} options={YES_NO('Chỉ bản mặc định', 'Không phải bản mặc định')} width="md:w-48" />
    </>
  )
}

/** Bốn bộ lọc nâng cao (BE-5): loại mã của sản phẩm, còn dòng chưa có mã, bản thay hay bản gốc, khoảng ngày cập nhật. `hideRole`: bảng của một mã thì ô loại mã vô nghĩa. */
export function BomAdvancedFilters({ values, setFilter, hideRole }: Omit<FieldsProps, 'stacked'> & { hideRole?: boolean }) {
  const canFormula = usePermission().can('bom_formula', 'read')
  const roles = ITEM_ROLE.filter((o) => canFormula || !FORMULA_ROLES.includes(Number(o.value)))
  const range = (
    <DateRangePicker from={values.from} to={values.to} placeholder="Chọn khoảng ngày" className="w-full" onChange={(from, to) => setFilter({ [K.from]: from || null, [K.to]: to || null })} />
  )
  return (
    <>
      {!hideRole && <FilterPick stacked label="Loại mã của sản phẩm" value={values.role} onChange={(v) => setFilter({ [K.role]: orNull(v) })} options={roles} />}
      <FilterPick stacked label="Dòng chưa có mã" value={values.unnamed} onChange={(v) => setFilter({ [K.unnamed]: orNull(v) })} options={YES_NO('Còn dòng chưa có mã', 'Đã có mã đủ')} />
      <FilterPick stacked label="Loại bản" value={values.revision} onChange={(v) => setFilter({ [K.revision]: orNull(v) })} options={YES_NO('Bản thay của bản khác', 'Bản gốc')} />
      <QuickFilterField label="Cập nhật trong khoảng ngày">{range}</QuickFilterField>
    </>
  )
}
