import { ChevronDown } from 'lucide-react'
import { useMemo, useState } from 'react'

import { cn } from '@/shared/utils/cn'
import { matchesVietnamese } from '@/shared/utils/vn-text'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'

export interface UnitChoice {
  id: number
  name: string
}

/** Danh sách dài hơn thì bắt gõ tìm (như `SearchSelect`). */
const MAX_VISIBLE = 40

interface UnitPickCellProps {
  value: number | null
  /** Danh mục đơn vị (đang dùng). */
  units: UnitChoice[]
  /** Đơn vị từng ghi trên chứng từ mua của mã, có trong danh mục: đứng đầu danh sách. */
  preferred: UnitChoice[]
  onChange: (unitId: number | null) => void
  productCode: string
  disabled?: boolean
}

/**
 * Ô *Đơn vị chọn* (plan 261224 mục 3.5 bước 2). Bảng trăm dòng mà dựng sẵn trăm ô chọn đủ danh mục thì nặng, nên ô chỉ là
 * một nút; danh sách chỉ dựng khi bấm mở. Bấm trong ô không mở popup dòng.
 */
export function UnitPickCell({ value, units, preferred, onChange, productCode, disabled }: UnitPickCellProps) {
  const [open, setOpen] = useState(false)
  const label = units.find((unit) => unit.id === value)?.name ?? preferred.find((unit) => unit.id === value)?.name

  return (
    <span onClick={(event) => event.stopPropagation()}>
      <Popover open={open} onOpenChange={setOpen}>
        <PopoverTrigger asChild>
          <Button
            type="button"
            variant="outline"
            size="sm"
            disabled={disabled}
            aria-label={`Đơn vị chọn cho ${productCode}`}
            className={cn('h-8 w-full justify-between font-normal', !label && 'text-muted-foreground')}
          >
            <span className="truncate">{label ?? (value ? `Đơn vị ${value}` : 'Chọn đơn vị')}</span>
            <ChevronDown className="size-3.5 opacity-60" aria-hidden />
          </Button>
        </PopoverTrigger>
        <PopoverContent align="start" className="w-60 p-2">
          {open && (
            <UnitPickList
              value={value}
              units={units}
              preferred={preferred}
              onPick={(unitId) => {
                onChange(unitId)
                setOpen(false)
              }}
            />
          )}
        </PopoverContent>
      </Popover>
    </span>
  )
}

function UnitPickList({
  value,
  units,
  preferred,
  onPick,
}: {
  value: number | null
  units: UnitChoice[]
  preferred: UnitChoice[]
  onPick: (unitId: number | null) => void
}) {
  const [keyword, setKeyword] = useState('')
  const list = useMemo(() => {
    const preferredIds = new Set(preferred.map((unit) => unit.id))
    const all = [...preferred, ...units.filter((unit) => !preferredIds.has(unit.id))]
    return all.filter((unit) => matchesVietnamese(unit.name, keyword))
  }, [keyword, preferred, units])

  return (
    <div className="flex flex-col gap-1.5">
      <Input
        autoFocus
        value={keyword}
        onChange={(event) => setKeyword(event.target.value)}
        placeholder="Tìm đơn vị…"
        aria-label="Tìm đơn vị"
        className="h-8"
      />
      <div className="max-h-60 overflow-y-auto" role="listbox" aria-label="Danh mục đơn vị">
        {list.slice(0, MAX_VISIBLE).map((unit, index) => (
          <button
            key={unit.id}
            type="button"
            role="option"
            aria-selected={unit.id === value}
            onClick={() => onPick(unit.id)}
            className={cn(
              'hover:bg-accent flex w-full items-center rounded px-2 py-1 text-left text-sm',
              unit.id === value && 'bg-accent font-medium',
              index === preferred.length - 1 && !keyword && 'border-b',
            )}
          >
            {unit.name}
          </button>
        ))}
        {list.length === 0 && <p className="text-muted-foreground px-2 py-1 text-sm">Không có đơn vị nào khớp.</p>}
        {list.length > MAX_VISIBLE && (
          <p className="text-muted-foreground px-2 py-1 text-xs">Gõ thêm để thu hẹp, còn {list.length - MAX_VISIBLE} đơn vị.</p>
        )}
      </div>
      {value !== null && (
        <Button type="button" variant="ghost" size="sm" className="h-7 justify-start" onClick={() => onPick(null)}>
          Bỏ chọn
        </Button>
      )}
    </div>
  )
}
