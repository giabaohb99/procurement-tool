import { useState } from 'react'
import { toast } from 'sonner'

import { confirm } from '@/shared/ui/confirm-dialog'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import type { SupplierCodeAction } from '../utils/supplier-code-actions'
import { supplierCodeErrorText } from '../utils/supplier-code-feedback'
import { useSupplierCodeMutations } from './use-product-supplier-codes'

interface Options {
  /** Bộ chặn bấm đúp CHUNG của tab (cùng bộ với nút Duyệt), để hai thao tác ở hai dòng không chạy song song. */
  once: (task: () => unknown | Promise<unknown>) => Promise<void>
  onEdit: (pair: ProductSupplierCode) => void
  onApprove: (pair: ProductSupplierCode) => void
}

/**
 * Xử lý thao tác của MỌI dòng ở một nơi (tab giữ một bản duy nhất): một bộ mutation, MỘT `useSingleFlight` chung nên bấm hai
 * dòng khác nhau không chạy song song, và một hộp *Ngưng* (`stopTarget`) thay vì mỗi dòng một hộp (rà mã CR-817).
 * Thao tác đổi dữ liệu (đặt mặc định, mở lại, xóa) hỏi xác nhận trước; ngưng hỏi qua hộp lý do.
 */
export function useSupplierCodeRowHandlers({ once, onEdit, onApprove }: Options) {
  const { remove, setDefault, stop, reopen } = useSupplierCodeMutations()
  const [stopTarget, setStopTarget] = useState<ProductSupplierCode | null>(null)

  const run = (task: () => Promise<unknown>, done: string) =>
    once(async () => {
      try {
        await task()
        toast.success(done)
      } catch (error) {
        toast.error(supplierCodeErrorText(error))
      }
    })

  const label = (pair: ProductSupplierCode) => `${pair.supplier_code} ${pair.supplier_item_code || ''}`.trim()

  const askThenRun = async (
    ask: { title: string; message: string; confirmLabel: string; tone: 'danger' | 'default' },
    task: () => Promise<unknown>,
    done: string,
  ) => {
    if (await confirm(ask)) await run(task, done)
  }

  function handle(action: SupplierCodeAction, pair: ProductSupplierCode): void {
    switch (action) {
      case 'edit':
        return onEdit(pair)
      case 'approve':
        return onApprove(pair)
      case 'stop':
        return setStopTarget(pair)
      case 'setDefault':
        return void askThenRun(
          { title: 'Đặt mặc định', message: `Đặt cặp ${label(pair)} làm mặc định? Cặp mặc định cũ của cùng bộ sẽ thôi mặc định.`, confirmLabel: 'Đặt mặc định', tone: 'default' },
          () => setDefault.mutateAsync(pair.id),
          'Đã đặt mặc định',
        )
      case 'reopen':
        return void askThenRun(
          { title: 'Mở lại', message: `Mở lại cặp ${label(pair)}? Cặp sẽ về Chờ duyệt, phải duyệt lại.`, confirmLabel: 'Mở lại', tone: 'default' },
          () => reopen.mutateAsync(pair.id),
          'Đã mở lại, chờ duyệt',
        )
      case 'delete':
        return void askThenRun(
          { title: 'Xóa cặp mã', message: `Xóa cặp ${label(pair)}? Không hoàn tác được.`, confirmLabel: 'Xóa', tone: 'danger' },
          () => remove.mutateAsync(pair.id),
          'Đã xóa',
        )
    }
  }

  const confirmStop = (note: string) => {
    const target = stopTarget
    if (!target) return
    void run(async () => {
      await stop.mutateAsync({ id: target.id, note })
      setStopTarget(null)
    }, 'Đã ngưng')
  }

  return { handle, stopTarget, closeStop: () => setStopTarget(null), confirmStop, stopPending: stop.isPending }
}
