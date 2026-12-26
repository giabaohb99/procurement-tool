import { useState } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { LEGAL_PARTY_ROLE_CODE, PRODUCT_LEGAL_DISPLAY_CODE, PRODUCT_LEGAL_STATUS, PRODUCT_LEGAL_STATUS_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { useLegalCheck, useLegalName } from '../hooks/use-legal-names'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { LegalRecord } from '../types/legal'
import type { Product } from '../types/product'
import { todayInVietnam } from '../utils/legal-validity'
import { summarizeProductLegal } from '../utils/product-legal-summary'
import { describeLegalUsage } from '../utils/product-legal-usage'
import { LegalNamePickerDialog } from './legal-name-picker-dialog'
import { LegalRecordFormDialog } from './legal-record-form-dialog'
import { ProductLegalRecordList } from './product-legal-record-list'
import { ProductLegalStatusDialog } from './product-legal-status-dialog'
import { ProductLegalVerdict, ProductLegalVerdictSkeleton } from './product-legal-verdict'
import { ProductTabSection } from './product-tab-section'

const labelOf = (options: readonly { value: string; label: string }[], value: number) => options.find((o) => o.value === String(value))?.label ?? ''

/** Công ty được dùng tên của từng hồ sơ (*Bên được dùng tên*); hồ sơ chưa ghi bên này thì không có trong bảng tra. */
function getCompanyByRecord(records: LegalRecord[] | undefined): Map<number, string> {
  const result = new Map<number, string>()
  for (const record of records ?? []) {
    const names = record.parties.filter((p) => p.party_role === LEGAL_PARTY_ROLE_CODE.LESSEE).map((p) => p.company_name || p.supplier_name || p.party_name)
    const text = [...new Set(names.filter(Boolean))].join(', ')
    if (text) result.set(record.id, text)
  }
  return result
}

type Dialog = 'pick' | 'status' | 'record' | null

/**
 * Tab *Pháp lý* của trang mã, hiện khi có `legal_name.read`; kiểm pháp lý chạy MỘT lượt khi mở tab và chỉ CẢNH BÁO, không chặn việc nào.
 * Xếp theo thứ tự người đọc cần (duoc-CR-896): câu trả lời (giấy còn hạn không, giấy nào tới hạn trước), hai ô người ta sửa được
 * (tên đăng ký, dấu tay của người phụ trách) kèm nút của từng ô, rồi giấy tờ và các hồ sơ khác. Dấu tay KHÔNG đứng cạnh kết luận máy: trước đây *Còn hạn* nằm cạnh
 * *Không áp dụng* làm người đọc tưởng hai câu trái nhau.
 */
export function ProductLegalTab({ product, formDirty = false }: { product: Product; formDirty?: boolean }) {
  const { can } = usePermission()
  const canWrite = can('legal_name', 'write')
  const { linkProducts } = useLegalMutations()
  const check = useLegalCheck(product.id, can('legal_name', 'read'))
  const legalName = useLegalName(product.legal_name_id ?? null, can('legal_name', 'read'))
  const [dialog, setDialog] = useState<Dialog>(null)
  const nameId = product.legal_name_id ?? null
  const usage = describeLegalUsage(product)
  const label = `${product.code} · ${product.name}`

  //  Đổi pháp lý xong thì bản ghi nạp lại và biểu mẫu Thông tin đặt về bản mới: đang sửa dở sẽ mất chữ, nên nhắc lưu trước.
  const guardDirtyForm = (action: () => void) => {
    if (formDirty) toast.warning('Phần Thông tin đang sửa dở. Bấm Lưu trước rồi hãy đổi pháp lý.')
    else action()
  }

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
  const summary = result && nameId ? summarizeProductLegal(result, todayInVietnam()) : null
  const companyByRecord = getCompanyByRecord(legalName.data?.records)
  const scopesByRecord = new Map((legalName.data?.records ?? []).map((r) => [r.id, r.scopes]))
  const sharedCount = legalName.data?.product_count ?? 0
  const legalStatus = product.legal_status ?? 0
  //  Mã có tên pháp lý (hoặc thành phẩm đang thiếu tên) mà còn *Không áp dụng* nghĩa là chưa ai đánh dấu, không phải đã xét và thấy không cần.
  const isUnmarked = legalStatus === PRODUCT_LEGAL_STATUS_CODE.NOT_APPLICABLE && (Boolean(nameId) || usage.isMissing)
  const statusLabel = product.legal_status_label || labelOf(PRODUCT_LEGAL_STATUS, legalStatus)

  const renderVerdict = () => {
    if (!nameId) return <ProductLegalVerdict display={null} isMissing={usage.isMissing} title={usage.emptyTitle} detail={`${usage.emptyDetail}${product.legal_name ? ` Chữ đang ghi trên mã: ${product.legal_name}.` : ''}`} />
    if (check.isLoading) return <ProductLegalVerdictSkeleton />
    if (check.isError) return <p className="text-sm text-destructive">Không kiểm được, thử tải lại</p>
    if (!result || !summary) return <p className="text-sm text-muted-foreground">Chưa có dữ liệu</p>
    return <ProductLegalVerdict display={summary.decided || result.display === PRODUCT_LEGAL_DISPLAY_CODE.NO_APPLICABLE_RECORD ? result.display : null} title={summary.title} detail={summary.detail} />
  }

  return (
    <ProductTabSection>
      {renderVerdict()}
      <dl className="grid gap-x-8 gap-y-3 border-t pt-4 text-sm md:grid-cols-2">
        <div className="min-w-0 space-y-1">
          <dt className="text-xs text-muted-foreground">{usage.nameLabel}</dt>
          <dd className="flex flex-wrap items-center gap-x-3 gap-y-1">
            {nameId ? (
              <Link to={appRoutes.production.legalNameDetail(nameId)} className="font-medium text-primary [overflow-wrap:anywhere] hover:underline">
                {product.legal_name || `#${nameId}`}
              </Link>
            ) : (
              <span className="text-muted-foreground">Chưa gắn</span>
            )}
            {canWrite && (
              <span className="flex shrink-0 items-center gap-2">
                <Button type="button" size="sm" variant="outline" onClick={() => guardDirtyForm(() => setDialog('pick'))}>{nameId ? 'Đổi tên khác' : 'Gắn tên'}</Button>
                {nameId && <Button type="button" size="sm" variant="ghost" className="text-muted-foreground" disabled={linkProducts.isPending} onClick={() => guardDirtyForm(() => void unlink())}>Bỏ tên</Button>}
              </span>
            )}
          </dd>
          {nameId && (
            <dd className="text-xs text-muted-foreground">
              {usage.isNeeded ? 'Mỗi mã chỉ gắn một tên.' : 'Loại hàng này thường không cần tên pháp lý. Gắn nhầm thì bấm Bỏ tên.'}{sharedCount > 1 && ` Tên này đang dùng chung cho ${formatQuantity(sharedCount)} mã.`}
            </dd>
          )}
        </div>
        <div className="min-w-0 space-y-1">
          <dt className="text-xs text-muted-foreground">Người phụ trách tự đánh dấu (đặt tay, máy không tự đổi)</dt>
          <dd className="flex flex-wrap items-center gap-x-3 gap-y-1">
            <span className={cn('font-medium', legalStatus === PRODUCT_LEGAL_STATUS_CODE.MISSING_DOCS && 'text-destructive', isUnmarked && 'font-normal text-muted-foreground')}>
              {isUnmarked ? 'Chưa đánh dấu' : statusLabel}
            </span>
            {canWrite && (
              <Button type="button" size="sm" variant="outline" aria-label="Đổi trạng thái pháp lý" onClick={() => guardDirtyForm(() => setDialog('status'))}>{isUnmarked ? 'Đánh dấu' : 'Đổi'}</Button>
            )}
          </dd>
        </div>
      </dl>
      {nameId && summary && <ProductLegalRecordList legalNameId={nameId} decided={summary.decided} others={summary.others} companyByRecord={companyByRecord} scopesByRecord={scopesByRecord} onAdd={can('legal_name', 'create') ? () => guardDirtyForm(() => setDialog('record')) : undefined} />}
      {dialog === 'pick' && <LegalNamePickerDialog productId={product.id} productLabel={label} current={nameId ? { id: nameId, name: product.legal_name || `#${nameId}` } : null} onClose={() => setDialog(null)} />}
      {dialog === 'record' && nameId && (
        <LegalRecordFormDialog
          nameId={nameId}
          description={`Hồ sơ mới thêm vào tên ${product.legal_name || `#${nameId}`}${sharedCount > 1 ? `, áp dụng cho cả ${formatQuantity(sharedCount)} mã đang dùng tên này` : ''}. Lưu xong thì mở hồ sơ để nhập giấy tờ, các bên và phạm vi.`}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog === 'status' && <ProductLegalStatusDialog productId={product.id} current={product.legal_status ?? 0} onClose={() => setDialog(null)} />}
    </ProductTabSection>
  )
}
