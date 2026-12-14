import { usePermission } from '@/core/authorization/use-permission'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useProductBoms } from '../hooks/use-boms'
import { pickInitialBomId } from '../utils/bom-actions'
import { BomDetailPanel } from './bom-detail-panel'
import { BomVersionTable } from './bom-version-table'

/**
 * Tab **Định mức** của trang chi tiết mã (duoc-CR-817 phase 02). Danh sách bản của mã, rồi chi tiết bản đang chọn:
 * `?bom=<id>` nếu id đó thuộc mã này, không thì bản hiệu lực mặc định, không thì bản số lớn nhất. Tab chỉ hiện với người có
 * `bom.read` (khai ở `product-detail-tabs.tsx`); hook vẫn truyền `enabled` để lưới an toàn không ăn 403.
 */
export function ProductBomTab({ productId }: { productId: number }) {
  const { can } = usePermission()
  const canRead = can('bom', 'read')
  const [bomParam, setBomParam] = useUrlParamState('bom', '')
  const { data, isLoading, isError, refetch } = useProductBoms(productId, { enabled: canRead })
  const boms = data?.items
  const selectedId = boms ? pickInitialBomId(boms, bomParam || null) : null

  if (!canRead) {
    return <p className="py-8 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem định mức.</p>
  }

  return (
    <div className="space-y-4">
      <BomVersionTable
        boms={boms}
        selectedId={selectedId}
        onSelect={(id) => setBomParam(String(id))}
        isLoading={isLoading}
        isError={isError}
        onRefresh={() => void refetch()}
      />
      {selectedId !== null && <BomDetailPanel bomId={selectedId} />}
    </div>
  )
}
