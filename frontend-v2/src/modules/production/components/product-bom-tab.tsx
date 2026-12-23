import { Plus, RotateCw } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useProductBoms } from '../hooks/use-boms'
import { pickInitialBomId } from '../utils/bom-actions'
import { BomCreateDialog } from './bom-create-dialog'
import { BomDetailPanel } from './bom-detail-panel'
import { BomVersionChips } from './bom-version-chips'
import { ProductTabMessage, ProductTabSection } from './product-tab-section'

/**
 * Tab **Định mức** của trang chi tiết mã (duoc-CR-817 phase 02, bố cục làm lại duoc-CR-826). Một hàng đầu gồm dải chip chọn bản
 * (cuộn ngang khi nhiều) + nút Tải lại + nút Lập bản mới, rồi thẻ chi tiết của bản đang chọn: `?bom=<id>` nếu id đó thuộc mã
 * này, không thì bản hiệu lực mặc định, không thì bản số lớn nhất. Tab chỉ hiện với người có `bom.read` (khai ở
 * `product-detail-tabs.tsx`); hook vẫn truyền `enabled` để lưới an toàn không ăn 403.
 */
export function ProductBomTab({ productId, productLabel, unitName }: { productId: number; productLabel?: string; unitName?: string }) {
  const { can } = usePermission()
  const canRead = can('bom', 'read')
  const canCreate = can('bom', 'create')
  const [createOpen, setCreateOpen] = useState(false)
  const [bomParam, setBomParam] = useUrlParamState('bom', '')
  const { data, isLoading, isError, isFetching, refetch } = useProductBoms(productId, { enabled: canRead })
  const boms = data?.items
  //  Danh sách xếp bản mới trước nên bản đầu tiên có khai quy cách là số tham chiếu gần nhất.
  //  Bản mới lấy đơn vị tồn của MÃ, nên bản cũ khác đơn vị (vd Bao) không được làm tham chiếu cho Chai.
  const cartonSource = boms?.find((b) => Number(b.carton_qty) > 0 && (!unitName || b.base_unit_name === unitName))
  const selectedId = boms ? pickInitialBomId(boms, bomParam || null) : null

  if (!canRead) {
    return (
      <ProductTabSection>
        <ProductTabMessage>Bạn chưa được cấp quyền xem định mức.</ProductTabMessage>
      </ProductTabSection>
    )
  }

  return (
    <ProductTabSection
      lead={
        <BomVersionChips
          boms={boms}
          selectedId={selectedId}
          onSelect={(id) => setBomParam(String(id))}
          isLoading={isLoading}
          isError={isError}
          onRetry={() => void refetch()}
        />
      }
      actions={
        <>
          <Button
            type="button"
            size="icon"
            variant="outline"
            className="max-md:size-8"
            title="Tải lại các bản"
            aria-label="Tải lại các bản"
            disabled={isFetching}
            onClick={() => void refetch()}
          >
            <RotateCw className={isFetching ? 'size-4 animate-spin max-md:size-3.5' : 'size-4 max-md:size-3.5'} />
          </Button>
          {canCreate && (
            <>
              <Button type="button" className="max-md:h-8 max-md:gap-1 max-md:px-2.5 max-md:text-[13px]" onClick={() => setCreateOpen(true)}>
                <Plus className="size-4 max-md:size-3.5" />
                Lập bản mới
              </Button>
              <BomCreateDialog
                productId={productId}
                productLabel={productLabel ?? `Mã #${productId}`}
                unitName={unitName}
                cartonReference={cartonSource && { code: cartonSource.code, qty: Number(cartonSource.carton_qty) }}
                open={createOpen}
                onOpenChange={setCreateOpen}
              />
            </>
          )}
        </>
      }
    >
      {selectedId !== null && <BomDetailPanel bomId={selectedId} mode="tab" />}
    </ProductTabSection>
  )
}
