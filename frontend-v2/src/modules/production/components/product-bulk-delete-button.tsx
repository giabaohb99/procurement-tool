import { useQueryClient } from '@tanstack/react-query'
import { Trash2 } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { invalidateCrudRoots } from '@/shared/crud/use-crud'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { productBulkApi, type ProductDeleteCheck } from '../api/product-bulk-api'

interface ProductBulkDeleteButtonProps {
  selectedIds: number[]
  /** Xóa xong: các mã không xóa được, để giữ tick cho người dùng chuyển sang *Ngưng*. */
  onDeleted: (keptIds: number[]) => void
}

/** Nút **Xóa** các mã đã tick (duoc-CR-909): hỏi máy chủ mã nào đang có chứng từ trước, rồi chỉ xóa những mã xóa được. */
export function ProductBulkDeleteButton({ selectedIds, onDeleted }: ProductBulkDeleteButtonProps) {
  const once = useSingleFlight()
  const queryClient = useQueryClient()
  const [busy, setBusy] = useState(false)
  const [check, setCheck] = useState<ProductDeleteCheck | null>(null)

  const run = (task: () => Promise<void>) =>
    once(async () => {
      setBusy(true)
      try {
        await task()
      } catch (error) {
        toast.error(extractErrorMessage(error))
      } finally {
        setBusy(false)
      }
    })

  const openCheck = () => run(async () => setCheck(await productBulkApi.checkDelete(selectedIds)))
  const remove = ({ deletable, blocked }: ProductDeleteCheck) =>
    run(async () => {
      await productBulkApi.remove(deletable.map((p) => p.id))
      toast.success(`Đã xóa ${deletable.length} sản phẩm`)
      setCheck(null)
      invalidateCrudRoots(queryClient, '/api/products')
      onDeleted(blocked.map((p) => p.id))
    })

  return (
    <>
      <Button type="button" variant="outline" size="sm" className="text-destructive hover:text-destructive" disabled={busy} onClick={() => void openCheck()}>
        <Trash2 aria-hidden />Xóa
      </Button>
      {check && (
        <Dialog open onOpenChange={(open) => !open && !busy && setCheck(null)}>
          <DialogContent className="sm:max-w-lg">
            <DialogHeader>
              <DialogTitle>{check.deletable.length ? `Xóa ${check.deletable.length} sản phẩm?` : 'Không xóa được mã nào'}</DialogTitle>
              <DialogDescription>
                {check.deletable.length ? 'Xóa rồi không lấy lại được.' : 'Các mã đã chọn đều đang được dùng. Bấm Đổi trạng thái rồi chọn Ngưng để ẩn khỏi ô chọn.'}
              </DialogDescription>
            </DialogHeader>
            {check.deletable.length > 0 && (
              <p className="max-h-24 overflow-y-auto text-sm break-words">{check.deletable.map((p) => p.code).join(', ')}</p>
            )}
            {check.blocked.length > 0 && (
              <div className="space-y-1.5 text-sm">
                <p className="font-medium">Giữ lại {check.blocked.length} mã đang được dùng</p>
                <ul className="max-h-48 divide-y overflow-y-auto rounded-md border">
                  {check.blocked.map((p) => (
                    <li key={p.id} className="px-3 py-2">
                      <span className="font-medium">{p.code}</span>
                      <span className="block text-muted-foreground">{p.reason}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <DialogFooter>
              <Button type="button" variant="outline" disabled={busy} onClick={() => setCheck(null)}>{check.deletable.length ? 'Hủy' : 'Đóng'}</Button>
              {check.deletable.length > 0 && (
                <Button type="button" variant="destructive" disabled={busy} onClick={() => void remove(check)}>Xóa {check.deletable.length} sản phẩm</Button>
              )}
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}
    </>
  )
}
