import { toast } from 'sonner'

import { LinesTable } from '@/shared/data-table/lines-table'
import type { LinesTableColumn } from '@/shared/data-table/types'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import type { WasteLineDraft } from '../hooks/use-waste-line-draft'
import type { WasteLine, WasteLineInput } from '../types/bom-waste'
import { pickCopyName } from '../utils/pick-copy-name'
import { toastOnError } from '../utils/toast-on-error'
import { formatWasteBasis, type WasteBasisScope } from '../utils/waste-basis'
import { WasteLineCell, WasteLineDraftCell, WasteLineText, type WasteLineField } from './waste-line-cells'

const DEFAULT_NAME_WIDTH = 200

interface WasteLineTableProps<L extends WasteLine> {
  /** Mọi khoản, kể cả khoản đang bị ô tìm lọc bớt: STT tính theo đây. */
  lines: L[]
  /** Khoản nào được hiện; bỏ trống là hiện hết. */
  isVisible?: (line: L) => boolean
  /** Dòng đang gõ, do nơi gọi giữ vì nút *Thêm khoản* nằm ngoài bảng. */
  draftState: WasteLineDraft
  scope: WasteBasisScope
  /** Đơn vị ghi mờ cạnh số lượng, ví dụ *Chai*. */
  qtySuffix?: string
  /** Câu báo dưới tên khoản, ví dụ khoản chưa tính được. */
  readNote?: (line: L) => string
  canEdit: boolean
  emptyText?: string
  storageKey: string
  /** Bề rộng ban đầu của cột tên, đặt lớn khi bảng nằm trong khung rộng. */
  nameWidth?: number
  onAdd: (input: WasteLineInput) => Promise<unknown>
  onUpdate: (id: number, change: Partial<WasteLineInput>) => Promise<unknown>
  onRemove: (id: number) => Promise<unknown>
  /** Thêm lại khoản vừa xóa. */
  onRestore: (line: L) => Promise<unknown>
}

function buildColumns(nameWidth: number, canEdit: boolean): LinesTableColumn[] {
  const columns: LinesTableColumn[] = [
    { key: 'no', header: 'STT', width: 52, minWidth: 48, align: 'center', sortable: false },
    { key: 'name', header: 'Tên khoản', width: nameWidth, sortable: true },
    { key: 'qty', header: 'Số lượng', width: 130, align: 'right', sortable: true },
    { key: 'basis', header: 'Cách tính', width: 170, sortable: true },
  ]
  if (canEdit) columns.push({ key: 'actions', header: '', width: 52, minWidth: 48, align: 'center', sortable: false })
  return columns
}

/**
 * Bảng khoản hao hụt, dùng cho cả định mức lẫn bộ hao hụt (duoc-CR-924): sửa thẳng trong ô, rời ô là lưu; xóa không hỏi lại mà có
 * *Hoàn tác*. Khổ điện thoại mỗi khoản một thẻ.
 */
export function WasteLineTable<L extends WasteLine>(props: WasteLineTableProps<L>) {
  const { lines, isVisible, draftState, scope, qtySuffix = '', readNote, canEdit, emptyText = '', storageKey, nameWidth = DEFAULT_NAME_WIDTH, onAdd, onUpdate, onRemove, onRestore } = props
  const isMobile = useIsMobile()
  const shown = isVisible ? lines.filter(isVisible) : lines
  //  `null` là dòng đang gõ, luôn đứng cuối.
  const rows: (L | null)[] = draftState.draft ? [...shown, null] : shown

  const removeLine = async (line: L) => {
    if (!(await toastOnError(() => onRemove(line.id)))) return
    toast.success(`Đã xóa khoản ${line.name}`, { action: { label: 'Hoàn tác', onClick: () => void toastOnError(() => onRestore(line)) } })
  }
  const duplicateLine = ({ name, qty, basis }: L) =>
    toastOnError(() => onAdd({ name: pickCopyName(name, lines.map((l) => l.name)), qty: Number(qty), basis }))

  const renderField = (field: WasteLineField, line: L | null) => {
    if (!line) return <WasteLineDraftCell field={field} state={draftState} scope={scope} qtySuffix={qtySuffix} />
    const shared = { field, line, scope, qtySuffix, note: readNote?.(line) }
    if (!canEdit) return <WasteLineText {...shared} />
    return (
      <WasteLineCell
        {...shared}
        onSave={(change) => toastOnError(() => onUpdate(line.id, change))}
        onDuplicate={() => void duplicateLine(line)}
        onRemove={() => void removeLine(line)}
      />
    )
  }
  const readPosition = (line: L | null) => (line ? lines.indexOf(line) : lines.length) + 1

  if (isMobile) {
    return (
      <>
        {rows.length === 0 && <p className="py-4 text-center text-sm text-muted-foreground">{emptyText}</p>}
        <ul className="space-y-2">
          {rows.map((line) => (
            <li key={line?.id ?? 'draft'} className="space-y-2 rounded-lg border bg-card p-2.5 text-sm">
              <div className="flex items-start gap-2">
                <span className="w-5 shrink-0 pt-1.5 text-center text-xs text-muted-foreground">{readPosition(line)}</span>
                <div className="min-w-0 flex-1">{renderField('name', line)}</div>
                {canEdit && renderField('actions', line)}
              </div>
              <div className="grid grid-cols-[minmax(0,1fr)_minmax(0,1.6fr)] gap-2">
                {renderField('qty', line)}
                {renderField('basis', line)}
              </div>
            </li>
          ))}
        </ul>
      </>
    )
  }
  return (
    //  Dòng và đầu bảng thấp hơn mặc định (khoảng 33px); chỉ chỉnh ở đây vì `LinesTable` dùng chung cho nhiều màn.
    <div className="[&_th]:h-8">
      <LinesTable
        columns={buildColumns(nameWidth, canEdit)}
        rows={rows}
        storageKey={storageKey}
        rowKey={(line) => line?.id ?? 'draft'}
        renderCell={(key, line) => (key === 'no' ? readPosition(line) : renderField(key as WasteLineField, line))}
        //  Dòng đang gõ không có giá trị nên luôn nằm cuối dù đang xếp theo cột nào.
        getSortValue={(key, line) => {
          if (!line) return null
          if (key === 'name') return line.name
          if (key === 'qty') return Number(line.qty)
          return key === 'basis' ? formatWasteBasis(line.basis, scope.unit) : undefined
        }}
        cellClassName={() => 'py-0.5'}
        emptyMessage={emptyText}
        toolbar={<></>}
      />
    </div>
  )
}
