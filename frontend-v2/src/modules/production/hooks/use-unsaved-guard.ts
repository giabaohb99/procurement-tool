import { useEffect } from 'react'
import { useBlocker } from 'react-router-dom'

import { confirm } from '@/shared/ui/confirm-dialog'

/**
 * Chặn rời trang khi còn thay đổi chưa lưu (duoc-CR-824, phase 02 mục 4.13): `beforeunload` cho đóng tab / F5, `useBlocker` cho điều hướng
 * nội bộ kể cả nút Quay lại của trình duyệt. Hỏi bằng hộp xác nhận chung; chọn *Ở lại* thì giữ nguyên mọi thứ đang gõ.
 * Đổi `bom.id` (cùng trang, tham số khác) cũng là rời trang nên cũng hỏi.
 */
export function useUnsavedGuard(dirty: boolean) {
  useEffect(() => {
    if (!dirty) return
    const onBeforeUnload = (event: BeforeUnloadEvent) => event.preventDefault()
    window.addEventListener('beforeunload', onBeforeUnload)
    return () => window.removeEventListener('beforeunload', onBeforeUnload)
  }, [dirty])

  const blocker = useBlocker(({ currentLocation, nextLocation }) => dirty && currentLocation.pathname + currentLocation.search !== nextLocation.pathname + nextLocation.search)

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
