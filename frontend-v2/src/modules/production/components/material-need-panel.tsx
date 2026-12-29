import { useEffect, useState } from 'react'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { useBomWasteItems, useMaterialNeed } from '../hooks/use-bom-waste'
import type { BomExportScope } from '../hooks/use-bom-lifecycle-handlers'
import type { BomDetail } from '../types/bom'
import { isValidCalcQty } from '../utils/bom-calc-scope'
import { describePackSizes } from '../utils/bom-packing'
import { BomWarningList } from './bom-warning-list'
import { BomWasteSection } from './bom-waste-section'
import { MaterialNeedGroups } from './material-need-groups'
import { DEFAULT_NEED_QTY, MaterialQuantityBox } from './material-quantity-box'

const TYPING_DELAY_MS = 400

interface MaterialNeedPanelProps {
  bom: BomDetail
  /** Báo số lượng và mức chi tiết đang xem để *Xuất Excel* ra đúng như màn. */
  onScopeChange: (scope: BomExportScope | null) => void
}

/** Phần *Tính vật tư* trong trang định mức (duoc-CR-920, 924): mở ra là có kết quả cho số lượng tính sẵn, gõ số khác thì tự tính lại. */
export function MaterialNeedPanel({ bom, onScopeChange }: MaterialNeedPanelProps) {
  const canEdit = usePermission().can('bom', 'write') && bom.status !== BOM_STATUS_CODE.RETIRED
  const [qty, setQty] = useState(DEFAULT_NEED_QTY)
  const [showInner, setShowInner] = useState(false)
  const items = useBomWasteItems(bom.id)
  //  Chờ gõ xong mới tính: không thì gõ 750 sẽ tính cả cho 7 và 75. Đang xóa ô để gõ số khác thì giữ kết quả của số trước.
  const settledQty = useDebouncedValue(qty, TYPING_DELAY_MS)
  const [calcQty, setCalcQty] = useState(DEFAULT_NEED_QTY)
  if (settledQty !== calcQty && isValidCalcQty(settledQty)) setCalcQty(settledQty)
  const { data: result, isError, error, isFetching, refetch } = useMaterialNeed(bom.id, calcQty)

  const isStale = isFetching || qty !== calcQty

  useEffect(() => {
    onScopeChange(isValidCalcQty(qty) ? { levels: showInner ? 'all' : '1', qty } : null)
  }, [qty, showInner, onScopeChange])

  const unit = result?.unit_name || bom.base_unit_name || 'thành phẩm'

  return (
    <section aria-label="Tính vật tư" className="space-y-3">
      <h3 className="text-sm font-semibold">Tính vật tư</h3>
      <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_19rem]">
        <aside className="overflow-hidden rounded-lg border bg-card lg:sticky lg:top-4 lg:order-last">
          <MaterialQuantityBox qty={qty} unit={bom.base_unit_name} onChange={setQty} />
        </aside>
        <div className="min-w-0 space-y-4">
          {isError && (
            <div role="alert" className="rounded-lg border bg-card p-4 text-sm">
              <p className="text-destructive">{extractErrorMessage(error)}</p>
              <Button type="button" variant="outline" size="sm" className="mt-3" onClick={() => void refetch()}>Tính lại</Button>
            </div>
          )}
          {items.isError && <p role="alert" className="text-sm text-destructive">Không tải được các khoản đã khai, tải lại trang để thử lại.</p>}
          {items.data && <BomWasteSection bomId={bom.id} items={items.data} result={result} scope={{ unit, packs: describePackSizes(bom) }} canEdit={canEdit} />}
          {!result && !isError && <p className="px-1 text-sm text-muted-foreground">Đang tính…</p>}
          {result && !isError && (
            //  Đang tính lại thì số đang hiện là của lần trước: làm mờ để không ai chép nhầm.
            <div aria-busy={isStale} className={cn('space-y-4 transition-opacity', isStale && 'opacity-60')}>
              <MaterialNeedGroups lines={result.lines} showInner={showInner} onShowInnerChange={setShowInner} />
              <BomWarningList title="Cảnh báo khi tính" items={result.warnings.map((w, i) => ({ key: `${w.code}-${i}`, text: `${w.product_code}: ${w.message}` }))} />
            </div>
          )}
        </div>
      </div>
    </section>
  )
}
