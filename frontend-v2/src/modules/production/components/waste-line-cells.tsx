import { Copy, MoreHorizontal, Trash2, X } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { Input } from '@/shared/ui/input'
import { NumberInput } from '@/shared/ui/number-input'
import { cn } from '@/shared/utils/cn'
import type { WasteLineDraft } from '../hooks/use-waste-line-draft'
import type { WasteLine, WasteLineInput } from '../types/bom-waste'
import { formatDecimal } from '../utils/decimal-format'
import { buildWasteBasisOptions, formatWasteBasis, readMaxQty, readQtySuffix, type WasteBasisScope } from '../utils/waste-basis'
import { WasteNameField, WasteQtyField, WasteQtySuffix, MAX_WASTE_NAME, TABLE_FIELD_CLASS, TABLE_FIELD_SIZE } from './waste-inline-fields'
import { WasteLineNote } from './waste-line-note'
import { WasteLineSelect } from './waste-line-select'

export type WasteLineField = 'name' | 'qty' | 'basis' | 'actions'

interface WasteLineCellProps {
  field: WasteLineField
  line: WasteLine
  scope: WasteBasisScope
  /** Đơn vị ghi mờ cạnh số lượng, trống là không ghi; khoản phần trăm luôn ghi %. */
  qtySuffix: string
  /** Câu báo dưới tên khoản; trống là không có gì phải báo. */
  note?: string
  onSave: (change: Partial<WasteLineInput>) => Promise<boolean>
  onDuplicate: () => void
  onRemove: () => void
}

/** Một ô của khoản đã có: sửa tại chỗ, rời ô là lưu. */
export function WasteLineCell({ field, line, scope, qtySuffix, note, onSave, onDuplicate, onRemove }: WasteLineCellProps) {
  switch (field) {
    case 'name':
      return (
        <>
          <WasteNameField label={`Tên khoản ${line.name}`} saved={line.name} onSave={(name) => onSave({ name })} />
          {note && <WasteLineNote text={note} className="mt-0.5 md:px-2" />}
        </>
      )
    case 'qty':
      return <WasteQtyField label={`Số lượng ${line.name}`} saved={Number(line.qty)} suffix={readQtySuffix(line.basis, qtySuffix)} max={readMaxQty(line.basis)} onSave={(qty) => onSave({ qty })} />
    case 'basis':
      return <WasteLineSelect label={`Cách tính ${line.name}`} className={cn(TABLE_FIELD_SIZE, TABLE_FIELD_CLASS)} options={buildWasteBasisOptions(scope, line.basis)} value={line.basis} onChange={(basis) => void onSave({ basis })} />
    case 'actions':
      return (
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button type="button" size="icon-sm" variant="ghost" className="md:size-7" aria-label={`Thao tác khoản ${line.name}`} title="Thao tác">
              <MoreHorizontal className="size-4" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem onSelect={onDuplicate}><Copy /> Nhân bản</DropdownMenuItem>
            <DropdownMenuItem variant="destructive" onSelect={onRemove}><Trash2 /> Xóa</DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      )
  }
}

/** Một ô của khoản cho người chỉ xem. */
export function WasteLineText({ field, line, scope, qtySuffix, note }: Pick<WasteLineCellProps, 'field' | 'line' | 'scope' | 'qtySuffix' | 'note'>) {
  if (field === 'qty') return <span className="tabular-nums">{formatDecimal(line.qty)} <WasteQtySuffix text={readQtySuffix(line.basis, qtySuffix)} /></span>
  if (field === 'basis') return formatWasteBasis(line.basis, scope.unit)
  if (field === 'actions') return null
  return (
    <span className="[overflow-wrap:anywhere]">
      {line.name}
      {note && <WasteLineNote text={note} />}
    </span>
  )
}

/** Một ô của dòng đang gõ khoản mới. */
export function WasteLineDraftCell({ field, state, scope, qtySuffix }: { field: WasteLineField; state: WasteLineDraft; scope: WasteBasisScope; qtySuffix: string }) {
  const { draft, nameRef, change, cancel, setSelectOpen, fieldEvents } = state
  if (!draft) return null
  if (field === 'actions') {
    return (
      <Button type="button" variant="ghost" size="icon-sm" className="text-muted-foreground md:size-7" title="Bỏ dòng này" aria-label="Bỏ dòng khoản mới" onClick={cancel}>
        <X className="size-4" />
      </Button>
    )
  }
  return (
    <div {...fieldEvents}>
      {field === 'name' && (
        <Input ref={nameRef} autoFocus aria-label="Tên khoản mới" className={TABLE_FIELD_SIZE} placeholder="Tên khoản" autoComplete="off" maxLength={MAX_WASTE_NAME} value={draft.name} onChange={(e) => change({ name: e.target.value })} />
      )}
      {field === 'qty' && (
        <span className="flex items-center gap-1">
          <NumberInput groupWhileTyping aria-label="Số lượng khoản mới" className={cn('w-full text-right', TABLE_FIELD_SIZE)} placeholder="0" maxDecimals={3} max={readMaxQty(draft.basis)} value={draft.qty} onChange={(qty) => change({ qty })} />
          <WasteQtySuffix text={readQtySuffix(draft.basis, qtySuffix)} />
        </span>
      )}
      {field === 'basis' && (
        <WasteLineSelect label="Cách tính khoản mới" className={TABLE_FIELD_SIZE} options={buildWasteBasisOptions(scope, draft.basis)} value={draft.basis} onChange={(basis) => change({ basis })} onOpenChange={setSelectOpen} />
      )}
    </div>
  )
}
