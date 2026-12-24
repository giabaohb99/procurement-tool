import { useEffect } from 'react'
import { useBlocker } from 'react-router-dom'

import { confirm } from '@/shared/ui/confirm-dialog'

/**
 * Chặn rời trang khi còn thay đổi chưa lưu (duoc-CR-824, phase 02 mục 4.13): `beforeunload` cho đóng tab / F5, `useBlocker` cho điều hướng
 * nội bộ kể cả nút Quay lại của trình duyệt. Hỏi bằng hộp xác nhận chung; chọn *Ở lại* thì giữ nguyên mọi thứ đang gõ.
 * Đổi `bom.id` (cùng trang, tham số khác) cũng là rời trang nên cũng hỏi. `ignoreSearch`: trang giữ trạng thái mở / đóng thẻ ở `?tab=`
 * nên đổi riêng phần `?…` không phải rời trang (duoc-CR-897).
 */
export function useUnsavedGuard(dirty: boolean, { ignoreSearch = false }: { ignoreSearch?: boolean } = {}) {
  useEffect(() => {
    if (!dirty) return
    const onBeforeUnload = (event: BeforeUnloadEvent) => event.preventDefault()
    window.addEventListener('beforeunload', onBeforeUnload)
    return () => window.removeEventListener('beforeunload', onBeforeUnload)
  }, [dirty])

  const blocker = useBlocker(
    ({ currentLocation: from, nextLocation: to }) =>
      dirty && (from.pathname !== to.pathname || (!ignoreSearch && from.search !== to.search)),
  )

  useEffect(() => {
    if (blocker.state !== 'blocked') return
    let alive = true
    void confirm({
      title: 'Rời trang khi chưa lưu',
      message: 'Bạn có thay đổi chưa lưu. Rời trang sẽ mất những thay đổi đó.',
      confirmLabel: 'Rời trang',
      cancelLabel: 'Ở lại',
    }).then((leave) => {
      if (!alive) return
      if (leave) blocker.proceed()
      else blocker.reset()
    })
    return () => {
      alive = false
    }
  }, [blocker])
}

/** Bản dạng component của `useUnsavedGuard`, để trang chỉ gắn khi cần (`useBlocker` đòi bộ định tuyến kiểu data router). */
export function UnsavedGuard({ dirty, ignoreSearch }: { dirty: boolean; ignoreSearch?: boolean }) {
  useUnsavedGuard(dirty, { ignoreSearch })
  return null
}
