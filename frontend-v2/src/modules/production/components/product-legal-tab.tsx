import { useState, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { PRODUCT_LEGAL_DISPLAY_CODE, PRODUCT_LEGAL_STATUS } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { useLegalCheck } from '../hooks/use-legal-names'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalCheckResult } from '../types/legal'
import type { Product } from '../types/product'
import { LegalNamePickerDialog } from './legal-name-picker-dialog'
import { ProductLegalBadge } from './legal-state-badge'
import { ProductLegalRecordList } from './product-legal-record-list'
import { ProductLegalStatusDialog } from './product-legal-status-dialog'
import { ProductTabSection } from './product-tab-section'

const labelOf = (options: readonly { value: string; label: string }[], value: number) => options.find((o) => o.value === String(value))?.label ?? ''

/**
 * Câu giải thích dưới nhãn máy tính. Ba giá trị đầu của `PRODUCT_LEGAL_DISPLAY` nghĩa là chưa có giấy để tính nên máy lấy theo trạng thái tay;
 * *Chưa có hồ sơ áp dụng* thì nói việc cần làm thay cho câu của máy chủ (*loại bởi: mã*, khó hiểu, duoc-CR-883).
 */
function getCheckHint(result: LegalCheckResult | undefined): string {
  if (!result) return ''
  if (result.display === PRODUCT_LEGAL_DISPLAY_CODE.NO_APPLICABLE_RECORD)
    return 'Tên này có hồ sơ nhưng không hồ sơ nào áp dụng cho mã này. Mở hồ sơ để sửa phạm vi áp dụng, hoặc đổi sang tên pháp lý khác.'
  if (result.warning) return result.warning
  if (result.display <= PRODUCT_LEGAL_DISPLAY_CODE.COMPLETE) return 'Chưa có giấy tờ để máy tính, đang lấy theo trạng thái pháp lý.'
  return 'Máy tự tính theo hạn của giấy tờ.'
}

function LegalFact({ label, hint, children }: { label: string; hint: string; children: ReactNode }) {
  return (
    <div className="space-y-1 text-sm">
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="space-y-1">
        <div className="flex min-h-6 flex-wrap items-center gap-2">{children}</div>
        {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
      </dd>
    </div>
  )
}

type Dialog = 'pick' | 'status' | null

/**
 * Tab *Pháp lý* của trang mã (phase 03 mục 3.9), hiện khi có `legal_name.read`. Kiểm pháp lý chạy MỘT lượt khi mở tab (tab dựng lười) và
 * tự tải lại sau mỗi lần ghi (gốc `allLegal`). Hai nhãn TÁCH TÊN, không nhãn nào thắng: *Tình trạng giấy tờ* (máy tính, chín giá trị + câu giải thích)
 * và *Trạng thái pháp lý* (người phụ trách đặt) (nút đổi gác `legal_name.write`). Kiểm pháp lý chỉ CẢNH BÁO, không chặn việc nào.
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
  const statusLabel = product.legal_status_label || labelOf(PRODUCT_LEGAL_STATUS, product.legal_status ?? 0)
  return (
    <ProductTabSection
      lead={
        <div className="space-y-0.5">
          <div className="text-xs text-muted-foreground">Tên pháp lý</div>
          {nameId ? (
            <Link to={appRoutes.production.legalNameDetail(nameId)} className="font-semibold text-primary [overflow-wrap:anywhere] hover:underline">
              {product.legal_name || `#${nameId}`}
            </Link>
          ) : (
            <div className="text-sm text-muted-foreground">Chưa gắn tên pháp lý{product.legal_name ? ` (chữ trên mã: ${product.legal_name})` : ''}</div>
          )}
        </div>
      }
      actions={canWrite && (
        <>
          {nameId && <Button type="button" size="sm" variant="ghost" className="text-muted-foreground" disabled={linkProducts.isPending} onClick={() => void unlink()}>Bỏ tên</Button>}
          <Button type="button" size="sm" variant="outline" onClick={() => setDialog('pick')}>{nameId ? 'Đổi tên' : 'Gắn tên'}</Button>
        </>
      )}
    >
      <dl className="grid gap-4 border-t pt-4 md:grid-cols-2 max-md:border-t-0 max-md:pt-0">
        <LegalFact label="Tình trạng giấy tờ" hint={getCheckHint(result)}>
          {check.isLoading ? <Skeleton className="h-5 w-24" /> : check.isError ? <span className="text-destructive">Không kiểm được, thử tải lại</span> : result ? <ProductLegalBadge display={result.display} label={result.label} /> : <span className="text-muted-foreground">Chưa có dữ liệu</span>}
        </LegalFact>
        <LegalFact label="Trạng thái pháp lý" hint="Người phụ trách tự đặt, không đổi theo giấy tờ.">
          <span className="font-medium">{statusLabel}</span>
          {canWrite && (
            <Button type="button" variant="link" size="sm" className="h-auto p-0" aria-label="Đổi trạng thái pháp lý" onClick={() => setDialog('status')}>Đổi</Button>
          )}
        </LegalFact>
      </dl>
      {nameId && result?.records && <ProductLegalRecordList legalNameId={nameId} records={result.records} />}
      {dialog === 'pick' && <LegalNamePickerDialog productId={product.id} productLabel={label} current={nameId ? { id: nameId, name: product.legal_name || `#${nameId}` } : null} onClose={() => setDialog(null)} />}
      {dialog === 'status' && <ProductLegalStatusDialog productId={product.id} current={product.legal_status ?? 0} onClose={() => setDialog(null)} />}
    </ProductTabSection>
  )
}
