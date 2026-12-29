import { ExternalLink, Plus } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { useBomWasteItemMutations } from '../hooks/use-bom-waste'
import { useWasteLineDraft } from '../hooks/use-waste-line-draft'
import type { BomWasteItem, MaterialNeedResult, WasteCopyResult } from '../types/bom-waste'
import { formatDecimal } from '../utils/decimal-format'
import { notifyWasteCopy } from '../utils/notify-waste-copy'
import { toastOnError } from '../utils/toast-on-error'
import { isPackMissing, type WasteBasisScope } from '../utils/waste-basis'
import { WasteCopyPicker } from './waste-copy-picker'
import { WasteLineTable } from './waste-line-table'
import { WasteSetPicker } from './waste-set-picker'

interface BomWasteSectionProps {
  bomId: number
  items: BomWasteItem[]
  /** Lần tính gần nhất: số làm thêm. */
  result?: MaterialNeedResult
  scope: WasteBasisScope
  canEdit: boolean
}

/**
 * Khối *Hao hụt thành phẩm* (duoc-CR-924): các khoản của riêng định mức này chép từ một bộ hay từ định mức khác rồi sửa,
 * thêm, xóa ngay trong bảng. Liên kết *Bộ hao hụt* mở tab mới để không mất chữ đang gõ.
 */
export function BomWasteSection({ bomId, items, result, scope, canEdit }: BomWasteSectionProps) {
  const { add, update, remove, copy, addFromSet, removeMany } = useBomWasteItemMutations(bomId)
  const draftState = useWasteLineDraft((input) => toastOnError(() => add.mutateAsync(input)))

  const runCopy = (copyItems: () => Promise<WasteCopyResult>, source: string) =>
    void toastOnError(async () => notifyWasteCopy(await copyItems(), source, removeMany.mutateAsync))
  return (
    <section className="space-y-3 rounded-lg border bg-card p-3 sm:p-4" aria-label="Hao hụt thành phẩm">
      <div className="flex items-center justify-between gap-3">
        <h4 className="text-sm font-semibold">Hao hụt thành phẩm</h4>
        {canEdit && (
          <Link to={appRoutes.production.wasteSets} target="_blank" rel="noopener" className="inline-flex items-center gap-1 text-sm font-medium text-primary hover:underline">
            Bộ hao hụt <ExternalLink className="size-3.5" aria-hidden />
          </Link>
        )}
      </div>
      <p className="text-xs text-muted-foreground">Sản phẩm làm xong bị hư, phải làm bù. Hư riêng một vật tư thì nhập ở cột Hao hụt % của dòng đó.</p>
      {canEdit && (
        <div className="flex flex-wrap items-center gap-2">
          <div className="w-52 max-sm:w-full"><WasteSetPicker onPick={(id, name) => runCopy(() => addFromSet.mutateAsync(id), `bộ ${name}`)} /></div>
          <div className="w-52 max-sm:w-full"><WasteCopyPicker bomId={bomId} onPick={(id, code) => runCopy(() => copy.mutateAsync(id), code)} /></div>
          {/* Giữ con trỏ ở dòng đang gõ: không thì bấm nút là dòng tự lưu rồi đóng trước khi cú bấm tới nơi. */}
          <Button type="button" className="ml-auto h-9 px-3" onMouseDown={(e) => draftState.draft && e.preventDefault()} onClick={draftState.start}>
            <Plus className="size-4" aria-hidden /> Thêm khoản
          </Button>
        </div>
      )}
      <WasteLineTable
        lines={items}
        draftState={draftState}
        scope={scope}
        qtySuffix={scope.unit}
        readNote={(item) => (isPackMissing(item.basis, scope.packs) ? 'Chưa khai quy cách nên chưa tính' : '')}
        canEdit={canEdit}
        emptyText="Chưa khai khoản nào."
        storageKey="production.bom-waste-items"
        onAdd={add.mutateAsync}
        onUpdate={(id, change) => update.mutateAsync({ id, ...change })}
        onRemove={remove.mutateAsync}
        onRestore={({ name, qty, basis, waste_set_id }) => add.mutateAsync({ name, qty: Number(qty), basis, waste_set_id })}
      />
      {result && items.length > 0 && (
        <p className="text-sm">Làm thêm {formatDecimal(result.extra_qty)} {scope.unit}, tính vật tư cho {formatDecimal(result.make_qty)} {scope.unit}</p>
      )}
    </section>
  )
}
