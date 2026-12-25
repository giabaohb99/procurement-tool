import { RotateCcw } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { usePackFactors } from '../hooks/use-pack-factors'
import type { PackFactorSuggestion, PackUnitOption } from '../types/pack-factor'
import {
  NO_PACK_FACTOR,
  overrideNote,
  packFactorOptions,
  packFactorValue,
  recalculated,
  resolvePack,
  sameUnit,
  withPackFactor,
  withPackQty,
  withPackUnit,
  withStockQty,
  type PackEntry,
  type ResolvedPack,
} from '../utils/pack-entry'

/** Nhóm đơn vị đóng gói (`UnitCategory.PACKAGING`). */
const PACKAGING_CATEGORY = 6

/** Số liệu của phần *Nhập theo quy cách* mà nơi gọi cần để kiểm và gửi lên. */
export interface PackEntryData {
  /** `entry` đã gắn id đơn vị khi nơi gọi mới biết tên: dùng bản này để gửi lên. */
  entry: PackEntry
  units: PackUnitOption[]
  /** Đơn vị đếm đang chọn trong danh sách máy chủ trả (có `auto_factor`). */
  unit: PackUnitOption | null
  suggestions: PackFactorSuggestion[]
  resolved: ResolvedPack
  suggestionsLoading: boolean
  /** Danh sách đơn vị và quy cách lấy được; lỗi thì vẫn gõ quy cách được. */
  isError: boolean
  /** Gợi ý theo nhà cung cấp của dòng ĐMH (có `poItemId`): chữ *lần trước của nhà cung cấp này*. */
  bySupplier: boolean
}

/**
 * Hỏi đơn vị đếm, quy cách gợi ý của mã (hợp đồng quy đổi đợt 2 mục 6) và tính số vào kho. Gọi ở nơi giữ `entry` để dùng kết quả cho
 * kiểm và gửi; truyền kết quả xuống `PackEntryFields`. `poItemId`: dòng ĐMH đang nhận, gợi ý chỉ chọn sẵn quy cách của nhà cung cấp
 * trên ĐMH đó (c473d1f53).
 */
export function usePackEntry(
  productId: number | null | undefined,
  entry: PackEntry,
  enabled: boolean,
  poItemId: number | null = null,
): PackEntryData {
  const base = usePackFactors(productId, null, enabled, poItemId)
  //  Chưa có id: nhận đơn vị theo tên (đơn đặt theo Thùng mở sẵn với đơn vị của dòng), không có tên thì Thùng, rồi đơn vị đóng gói đầu.
  const boundId =
    entry.unitId ??
    (entry.unitName
      ? base.units.find((u) => sameUnit(u.name, entry.unitName))?.id
      : (base.units.find((u) => sameUnit(u.name, 'Thùng')) ?? base.units.find((u) => u.category === PACKAGING_CATEGORY))?.id) ??
    null
  const withUnit = usePackFactors(productId, boundId, enabled && boundId !== null, poItemId)
  const units = withUnit.units.length ? withUnit.units : base.units
  const unit = units.find((u) => u.id === boundId) ?? null
  const bound: PackEntry = boundId === entry.unitId ? entry : { ...entry, unitId: boundId, unitName: unit?.name ?? entry.unitName }
  const resolved = resolvePack(bound, withUnit.selectedFactor, unit?.auto_factor ?? null)
  return {
    entry: bound,
    units,
    unit,
    suggestions: withUnit.suggestions,
    resolved,
    suggestionsLoading: withUnit.isLoading,
    isError: base.isError || withUnit.isError,
    bySupplier: Boolean(poItemId),
  }
}

interface PackEntryFieldsProps {
  onChange: (entry: PackEntry) => void
  data: PackEntryData
  stockUnit: string
  /** Đơn đặt theo đơn vị đóng gói (Thùng): phải đếm theo đúng đơn vị đó, không đổi được (plan mục 5.5). */
  lockedUnit?: boolean
  /** Tiền tố `id` cho nhãn, để hai khối trên cùng màn không trùng. */
  idPrefix: string
  /** Lỗi đang hiện: tô đỏ ô thiếu. */
  showErrors?: boolean
  className?: string
}

/**
 * Ba ô *Số kiện hàng*, *Đơn vị đóng gói*, *Quy cách* và ô *Số vào kho* (plan mục 5.2, bản mẫu chủ dự án duyệt 23/12). Số vào kho tự
 * tính bằng số kiện × quy cách, sửa tay được; sửa tay thì hiện câu lệch và nút *Tính lại*. Quy cách không bắt buộc: chọn *Không có quy
 * cách* thì gõ thẳng tổng. Đơn vị đổi được bằng hệ số chung (Kg ra Gram) thì không hỏi quy cách.
 */
export function PackEntryFields({
  onChange,
  data,
  stockUnit,
  lockedUnit = false,
  idPrefix,
  showErrors = false,
  className,
}: PackEntryFieldsProps) {
  const [keyword, setKeyword] = useState('')
  const { entry, units, unit, suggestions, resolved } = data
  const asksFactor = !(unit?.auto_factor && unit.auto_factor > 0)
  const unitChoices = unit || !entry.unitId ? units : [{ id: entry.unitId, name: entry.unitName, category: 6, auto_factor: null }, ...units]
  const options = packFactorOptions(suggestions, keyword, entry.unitName, stockUnit, resolved.factor, data.bySupplier)
  const note = overrideNote(resolved, entry.packQty, entry.unitName, stockUnit)
  //  Chưa chọn quy cách nào (mã chưa có quy cách lần trước): nhắc chọn, đừng nói như đã chọn *Không có quy cách* (rà lượt 2).
  const factorUnpicked = resolved.factor === null && entry.factor === undefined
  const ids = {
    packQty: `${idPrefix}-pack-qty`,
    unit: `${idPrefix}-pack-unit`,
    factor: `${idPrefix}-pack-factor`,
    stockQty: `${idPrefix}-stock-qty`,
  }

  return (
    <div className={cn('grid gap-3 rounded-md border bg-muted/30 p-3', className)}>
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="space-y-1.5">
          <Label htmlFor={ids.packQty}>Số kiện hàng</Label>
          <NumberInput
            id={ids.packQty}
            value={entry.packQty}
            className={cn(showErrors && !(entry.packQty > 0) && 'border-destructive')}
            onChange={(packQty) => onChange(withPackQty(entry, packQty))}
          />
        </div>
        <div className="space-y-1.5">
          <Label htmlFor={ids.unit}>Đơn vị đóng gói</Label>
          <Select
            value={entry.unitId ? String(entry.unitId) : ''}
            disabled={lockedUnit}
            onValueChange={(value) => {
              const picked = unitChoices.find((u) => u.id === Number(value))
              if (picked) onChange(withPackUnit(entry, picked))
              setKeyword('')
            }}
          >
            <SelectTrigger
              id={ids.unit}
              aria-label="Đơn vị đóng gói"
              className={cn('w-full', showErrors && !entry.unitId && 'border-destructive')}
            >
              <SelectValue placeholder="Thùng, Hộp, Kiện...">{entry.unitName || undefined}</SelectValue>
            </SelectTrigger>
            <SelectContent>
              {unitChoices.map((u) => (
                <SelectItem key={u.id} value={String(u.id)}>
                  {u.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        {asksFactor ? (
          <div className="space-y-1.5">
            <Label htmlFor={ids.factor}>Quy cách</Label>
            <SearchSelect
              id={ids.factor}
              ariaLabel="Quy cách"
              value={factorUnpicked ? '' : packFactorValue(resolved.factor)}
              onChange={(value) => {
                onChange(withPackFactor(entry, value === NO_PACK_FACTOR ? null : Number(value)))
                setKeyword('')
              }}
              options={options}
              placeholder={entry.unitId ? 'Gõ số để tìm' : 'Chọn đơn vị trước'}
              disabled={!entry.unitId}
              searchInTrigger
              onSearchChange={setKeyword}
              emptyMessage="Gõ số, ví dụ 36"
            />
          </div>
        ) : (
          <div className="space-y-1.5">
            <Label className="text-muted-foreground">Quy cách</Label>
            <p className="flex h-9 items-center text-sm text-muted-foreground">
              Máy tự đổi: 1 {entry.unitName} = {unit?.auto_factor?.toLocaleString('vi-VN')} {stockUnit}
            </p>
          </div>
        )}
      </div>
      <div className="space-y-1.5">
        <Label htmlFor={ids.stockQty}>Số vào kho ({stockUnit || 'đơn vị tồn'})</Label>
        <div className="flex flex-wrap items-center gap-2">
          <NumberInput
            id={ids.stockQty}
            className={cn('w-40', showErrors && !(resolved.stockQty > 0) && 'border-destructive')}
            value={resolved.stockQty}
            onChange={(stockQty) => onChange(withStockQty(entry, stockQty))}
          />
          {resolved.overridden && (
            <Button type="button" variant="outline" size="sm" onClick={() => onChange(recalculated(entry))}>
              <RotateCcw className="size-3.5" />
              Tính lại
            </Button>
          )}
        </div>
        {note ? (
          <p className="text-xs text-warning">{note}</p>
        ) : factorUnpicked && asksFactor ? (
          <p className="text-xs text-muted-foreground">Chọn quy cách, hoặc chọn Không có quy cách để gõ tổng.</p>
        ) : resolved.factor === null ? (
          <p className="text-xs text-muted-foreground">Không có quy cách: gõ tổng số vào kho.</p>
        ) : (
          <p className="text-xs text-muted-foreground">Máy tính bằng số kiện × quy cách; sửa được nếu đếm thực tế lệch.</p>
        )}
      </div>
    </div>
  )
}
