import { ExternalLink } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_BIZ_STATUS, PRODUCT_LEGAL_STATUS } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { useLegalCheck } from '../hooks/use-legal-names'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { Product } from '../types/product'
import { LegalNamePickerDialog } from './legal-name-picker-dialog'
import { ExpiryStateBadge, ProductLegalBadge } from './legal-state-badge'
import { ProductLegalStatusDialog } from './product-legal-status-dialog'
import { ProductTabSection } from './product-tab-section'

const DIMENSION_LABEL: Record<string, string> = { product: 'mã', brand: 'thương hiệu', company: 'công ty', processor: 'nơi gia công' }
const labelOf = (options: readonly { value: string; label: string }[], value: number) => options.find((o) => o.value === String(value))?.label ?? ''

type Dialog = 'pick' | 'status' | null

/**
 * Tab *Pháp lý* của trang mã (phase 03 mục 3.9), hiện khi có `legal_name.read`. Kiểm pháp lý chạy MỘT lượt khi mở tab (tab dựng lười) và
 * tự tải lại sau mỗi lần ghi (gốc `allLegal`). Hai nhãn TÁCH TÊN, không nhãn nào thắng: *Tình trạng giấy tờ (máy tính)* (chín giá trị + câu cảnh báo)
 * và *Trạng thái pháp lý (người phụ trách đặt)* (nút đổi gác `legal_name.write`). Kiểm pháp lý chỉ CẢNH BÁO, không chặn việc nào.
 */
export function ProductLegalTab({ product }: { product: Product }) {
  const { can } = usePermission()
  const canWrite = can('legal_name', 'write')
  const { linkProducts } = useLegalMutations()
  const check = useLegalCheck(product.id, can('legal_name', 'read'))
  const [dialog, setDialog] = useState<Dialog>(null)
  const nameId = product.legal_name_id ?? null
  const label = `${product.code} · ${product.name}`

  const unlink = async () => {
    const ok = await confirm({
      title: 'Bỏ tên pháp lý khỏi mã?',
      message: `Mã ${product.code} sẽ không còn gắn tên pháp lý trong danh mục. Chữ tên pháp lý cũ vẫn giữ trên mã (chỉ ô chữ), muốn đổi thì sửa ở biểu mẫu mã.`,
      confirmLabel: 'Bỏ tên',
    })
    if (!ok) return
    try {
      await linkProducts.mutateAsync({ productIds: [product.id], legalNameId: null })
      toast.success('Đã bỏ tên pháp lý khỏi mã')
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }

  const result = check.data
  return (
    <ProductTabSection>
      <div className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="min-w-0 text-sm">
            <span className="text-muted-foreground">Tên pháp lý: </span>
            {nameId ? (
              <Link to={appRoutes.production.legalNameDetail(nameId)} className="inline-flex items-center gap-1 font-medium text-primary hover:underline">
                {product.legal_name || `#${nameId}`} <ExternalLink className="size-3" />
              </Link>
            ) : <span className="text-muted-foreground">Chưa gắn tên pháp lý{product.legal_name ? ` (chữ trên mã: ${product.legal_name})` : ''}</span>}
          </div>
          {canWrite && (
            <div className="flex gap-2">
              <Button type="button" size="sm" variant="outline" onClick={() => setDialog('pick')}>{nameId ? 'Đổi tên' : 'Gắn tên'}</Button>
              {nameId && <Button type="button" size="sm" variant="outline" disabled={linkProducts.isPending} onClick={() => void unlink()}>Bỏ tên</Button>}
            </div>
          )}
        </div>
        <div className="space-y-1 text-sm">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-muted-foreground" title="Máy tính tự suy ra từ tên pháp lý và giấy tờ còn hạn của mã; đổi khi giấy hết hạn hay được gia hạn.">Tình trạng giấy tờ (máy tính):</span>
            {check.isLoading ? <Skeleton className="h-5 w-24" /> : check.isError ? <span className="text-destructive">Không kiểm được, thử tải lại</span> : result ? <ProductLegalBadge display={result.display} label={result.label} /> : <span className="text-muted-foreground">Chưa có dữ liệu</span>}
          </div>
          {result?.warning && <p className="rounded-md bg-amber-500/10 px-3 py-2 text-amber-800 dark:text-amber-200">{result.warning}</p>}
        </div>
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="text-muted-foreground" title="Người phụ trách tự đặt tay, không đổi theo giấy tờ; danh sách mã lọc theo ô này, nên mã có giấy hết hạn vẫn có thể mang nhãn khác.">Trạng thái pháp lý (người phụ trách đặt):</span>
          <span className="font-medium">{product.legal_status_label || labelOf(PRODUCT_LEGAL_STATUS, product.legal_status ?? 0)}</span>
          {canWrite && <Button type="button" size="sm" variant="outline" onClick={() => setDialog('status')}>Đổi trạng thái pháp lý</Button>}
        </div>
      </div>
      {nameId && result?.records && (
        <section className="space-y-2 border-t pt-4">
          <h4 className="text-sm font-semibold">Hồ sơ của tên này</h4>
          {result.records.length === 0 ? <p className="text-sm text-muted-foreground">Tên này chưa có hồ sơ đang dùng.</p> : (
            <ul className="space-y-2 text-sm">
              {result.records.map((r) => (
                <li key={r.id} className="flex flex-wrap items-center gap-x-2 gap-y-1 rounded-md border bg-muted/30 p-2.5">
                  <Link to={`${appRoutes.production.legalNameDetail(nameId)}#record-${r.id}`} className="font-medium text-primary hover:underline">Hồ sơ số {r.record_no}</Link>
                  <span className="text-muted-foreground">{labelOf(LEGAL_BIZ_STATUS, r.biz_status)}</span>
                  {r.applies ? <ExpiryStateBadge state={r.state} label={r.state_label} /> : <span className="text-xs text-muted-foreground">Không áp dụng cho mã này (loại bởi {r.excluded_by.map((d) => DIMENSION_LABEL[d] ?? d).join(', ')})</span>}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
      {dialog === 'pick' && <LegalNamePickerDialog productId={product.id} productLabel={label} current={nameId ? { id: nameId, name: product.legal_name || `#${nameId}` } : null} onClose={() => setDialog(null)} />}
      {dialog === 'status' && <ProductLegalStatusDialog productId={product.id} current={product.legal_status ?? 0} onClose={() => setDialog(null)} />}
    </ProductTabSection>
  )
}
