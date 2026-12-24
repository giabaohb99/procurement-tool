import { useQueryClient } from '@tanstack/react-query'
import { useCallback, useRef } from 'react'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'
import { getCrudQueryKey, type CrudRecord } from '@/shared/crud'
import { confirm } from '@/shared/ui/confirm-dialog'
import { productBatchApi } from '../api/product-batch-api'
import type { SimilarProduct } from '../types/attribute'
import { ATTRIBUTE_DRAFT_FIELD, toAttributePatch } from '../utils/product-attribute-draft'
import { buildLabelUrl } from '../utils/product-label'
import { VARIANT_FIELD, type VariantRow } from '../utils/product-variants'

/** Phần tạo nhiều mã một lượt của trang Thêm sản phẩm (duoc-CR-888): giữ bảng đang hiện và gửi đúng bảng đó khi bấm Tạo. */
export function useCreateProductBatch(hasImages: boolean) {
  const client = useQueryClient()
  const rows = useRef<VariantRow[]>([])
  const setRows = useCallback((next: VariantRow[]) => {
    rows.current = next
  }, [])

  const createBatch = async (payload: CrudRecord): Promise<boolean> => {
    const list = rows.current
    const isConfirmed = await confirm({
      title: `Tạo ${list.length} mã hàng mới`,
      message: `Mã hàng không sửa được sau khi tạo. Tạo các mã: ${list.map((row) => row.code).join(', ')}?${hasImages ? ' Ảnh đã chọn không gắn vào các mã này, hãy thêm ảnh ở từng mã.' : ''}`,
      confirmLabel: `Tạo ${list.length} mã`, cancelLabel: 'Xem lại', tone: 'default',
    })
    if (!isConfirmed) return false
    const base = Object.fromEntries(Object.entries(payload).filter(([key]) => ![VARIANT_FIELD, ATTRIBUTE_DRAFT_FIELD, 'code', 'name', 'barcode'].includes(key)))
    let created: SimilarProduct[]
    try {
      created = await productBatchApi.create({
        base, rows: list.map((row) => ({ code: row.code, name: row.name.trim(), items: toAttributePatch(row.drafts).filter((item) => !item.clear) })),
      })
    } catch {
      //  Câu lỗi đã hiện ở thông báo chung và chưa mã nào được tạo; kiểm lại để dòng trùng hiện ngay tại chỗ.
      void client.invalidateQueries({ queryKey: queryKeys.production.productBatchCheck('').slice(0, 2) })
      return false
    }
    toast.success(`Đã tạo ${list.length} mã`, {
      action: { label: 'In tem', onClick: () => window.open(buildLabelUrl(created.map((p) => p.id)), '_blank', 'noopener') },
    })
    void client.invalidateQueries({ queryKey: getCrudQueryKey('/api/products') })
    void client.invalidateQueries({ queryKey: queryKeys.production.attributeUsage })
    client.removeQueries({ queryKey: queryKeys.production.productCodeRun('', '').slice(0, 2) })
    return true
  }

  return { setRows, createInstead: (payload: CrudRecord, values: CrudRecord) => (values[VARIANT_FIELD] ? createBatch(payload) : null) }
}
