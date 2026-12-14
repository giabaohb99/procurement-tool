import { useRef } from 'react'
import { Upload, X } from 'lucide-react'

import {
  useDeletePurchaseRequestAttachment,
  usePurchaseRequestAttachments,
  useUploadPurchaseRequestAttachments,
} from '@/modules/procurement/hooks/use-purchase-request-support'
import { Button } from '@/shared/ui/button'

const ENTITY = 'sales_order_batch'

/**
 * Phiếu giao / chứng từ của MỘT lần sản xuất - nhận hàng của dòng đơn hàng (`entity = 'sales_order_batch'`, quyền theo đơn sản
 * xuất). Lần chưa lưu chưa có id nên chưa đính được — lưu các lần sản xuất trước rồi tải phiếu.
 */
export function SalesOrderBatchFiles({ batchId, editable }: { batchId?: number; editable: boolean }) {
  const inputRef = useRef<HTMLInputElement>(null)
  const { data: files } = usePurchaseRequestAttachments(ENTITY, batchId ?? 0)
  const upload = useUploadPurchaseRequestAttachments(ENTITY, batchId ?? 0)
  const remove = useDeletePurchaseRequestAttachment(ENTITY, batchId ?? 0)

  if (!batchId) return <span className="text-xs text-muted-foreground">Lưu lần này rồi tải phiếu</span>
  return (
    <div className="space-y-1">
      {editable && (
        <>
          <input
            ref={inputRef}
            type="file"
            multiple
            className="hidden"
            onChange={(event) => {
              const selected = Array.from(event.target.files ?? [])
              if (selected.length) void upload.mutateAsync({ files: selected })
              event.target.value = ''
            }}
          />
          <Button type="button" variant="outline" size="sm" disabled={upload.isPending} onClick={() => inputRef.current?.click()}>
            <Upload />
            {upload.isPending ? 'Đang tải' : 'Tải'}
          </Button>
        </>
      )}
      {(files ?? []).map((file) => (
        <div key={file.id} className="flex items-center gap-1">
          <a
            href={file.url}
            target="_blank"
            rel="noreferrer"
            title={file.filename}
            className="min-w-0 flex-1 truncate text-xs text-primary hover:underline"
          >
            {file.filename}
          </a>
          {editable && (
            <Button
              type="button"
              variant="ghost"
              size="icon-sm"
              className="text-destructive hover:text-destructive"
              title="Xóa tệp"
              disabled={remove.isPending}
              onClick={() => void remove.mutateAsync(file.id)}
            >
              <X />
            </Button>
          )}
        </div>
      ))}
    </div>
  )
}
