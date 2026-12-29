import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { useLegalCheck, useProductLegalNames } from '../hooks/use-legal-names'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import type { Product } from '../types/product'
import { describeLegalUsage } from '../utils/product-legal-usage'
import { LegalNamePickerDialog } from './legal-name-picker-dialog'
import { LegalRecordFormDialog } from './legal-record-form-dialog'
import { ProductLegalRecordList, type LegalNameRef } from './product-legal-record-list'
import { ProductTabSection } from './product-tab-section'

type Dialog = 'pick' | LegalNameRef | null

/**
 * Phần *Pháp lý* của trang mã, hiện khi có `legal_name.read`: bảng các pháp lý đang gắn, mỗi cái một tình trạng, gắn thêm hay bỏ từng cái ở đó
 * (duoc-CR-919). Không có câu kết luận chung hay dấu đặt tay (anh Được bỏ 29/12/2026): nhiều pháp lý thì tình trạng đọc ngay trên từng dòng.
 */
export function ProductLegalTab({ product, formDirty = false }: { product: Product; formDirty?: boolean }) {
  const { can } = usePermission()
  const canWrite = can('legal_name', 'write')
  const { unlinkProduct } = useLegalMutations()
  const check = useLegalCheck(product.id, can('legal_name', 'read'))
  const legalNames = useProductLegalNames(product.id, can('legal_name', 'read') && Boolean(product.legal_name_id))
  const [dialog, setDialog] = useState<Dialog>(null)
  const nameId = product.legal_name_id ?? null
  const usage = describeLegalUsage(product)
  const label = `${product.code} · ${product.name}`

  //  Đổi pháp lý xong thì bản ghi nạp lại và biểu mẫu Thông tin đặt về bản mới: đang sửa dở sẽ mất chữ, nên nhắc lưu trước.
  const guardDirtyForm = (action: () => void) => {
    if (formDirty) toast.warning('Phần Thông tin đang sửa dở. Bấm Lưu trước rồi hãy đổi pháp lý.')
    else action()
  }

  const names = nameId ? (legalNames.data ?? []) : []
  const unlink = async (name: LegalNameRef) => {
    const isLast = names.length === 1
    const ok = await confirm({
      title: 'Bỏ pháp lý khỏi mã?',
      message: `Mã ${product.code} sẽ không còn gắn pháp lý ${name.label}. ${isLast ? 'Chữ tên pháp lý cũ vẫn giữ trên mã (chỉ ô chữ), muốn đổi thì sửa ở biểu mẫu mã.' : 'Các pháp lý khác giữ nguyên; hồ sơ và giấy tờ không bị xóa.'}`,
      confirmLabel: 'Bỏ pháp lý',
    })
    if (!ok) return
    try {
      await unlinkProduct.mutateAsync({ productId: product.id, legalNameId: name.id })
      toast.success('Đã bỏ pháp lý khỏi mã')
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }

  const records = check.data?.records ?? []
  const decided = records.find((r) => r.id === check.data?.decided_record_id)

  return (
    <ProductTabSection>
      {!nameId && (
        <div className="space-y-2 text-sm">
          <p className="font-semibold">{usage.emptyTitle}</p>
          <p className="text-muted-foreground">{usage.emptyDetail}{product.legal_name ? ` Chữ đang ghi trên mã: ${product.legal_name}.` : ''}</p>
          {canWrite && <Button type="button" size="sm" variant="outline" onClick={() => guardDirtyForm(() => setDialog('pick'))}>Thêm pháp lý</Button>}
        </div>
      )}
      {nameId && !usage.isNeeded && <p className="text-xs text-muted-foreground">Loại hàng này thường không cần tên pháp lý. Gắn nhầm thì bấm nút ba chấm ở danh sách bên dưới, chọn Bỏ khỏi mã.</p>}
      {nameId && check.isError && <p className="text-sm text-destructive">Không kiểm được, thử tải lại</p>}
      {nameId && check.isLoading && <Skeleton className="h-24 w-full" aria-label="Đang kiểm pháp lý" />}
      {nameId && !check.isLoading && (
        <ProductLegalRecordList
          decided={decided}
          others={records.filter((r) => r !== decided)}
          names={names}
          onAttach={canWrite ? () => guardDirtyForm(() => setDialog('pick')) : undefined}
          onRemove={canWrite ? (name) => guardDirtyForm(() => void unlink(name)) : undefined}
          onAddRecord={can('legal_name', 'create') ? (name) => guardDirtyForm(() => setDialog(name)) : undefined}
        />
      )}
      {dialog === 'pick' && <LegalNamePickerDialog productId={product.id} productLabel={label} attachedIds={names.map((n) => n.id)} canCreate={can('legal_name', 'create')} onClose={() => setDialog(null)} />}
      {typeof dialog === 'object' && dialog && (
        <LegalRecordFormDialog nameId={dialog.id} description={`Hồ sơ của pháp lý ${dialog.label}. Lưu xong thì mở pháp lý để nhập giấy tờ, các bên và phạm vi.`} onClose={() => setDialog(null)} />
      )}
    </ProductTabSection>
  )
}
