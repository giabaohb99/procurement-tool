import { useQueryClient } from '@tanstack/react-query'
import { useCallback, useRef, useState } from 'react'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'

/**
 * Chạy MỘT thao tác của chuỗi điều phối sản xuất (xác nhận đơn, gửi NCC, ghi báo có hàng…): chặn bấm đúp bằng `useRef` đổi
 * ngay trong tick (`disabled={busy}` chỉ để báo hiệu — luật bốn bẫy biểu mẫu), xong thì nạp lại cả nhánh `coordination`
 * vì một thao tác ở lệnh gia công đổi luôn số trên đơn sản xuất và bảng kế hoạch, và nạp lại khối Lịch sử của bản ghi.
 *
 * Câu lỗi của máy chủ đã được lớp gọi API báo (trừ lời gọi `_silent`), nên lỗi trả `undefined` cho nơi gọi tự quyết.
 */
export function useCoordinationAction() {
  const qc = useQueryClient()
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)

  const run = useCallback(
    async <T>(call: () => Promise<T>, doneMessage?: string): Promise<T | undefined> => {
      if (busyRef.current) return undefined
      busyRef.current = true
      setBusy(true)
      try {
        const result = await call()
        void qc.invalidateQueries({ queryKey: queryKeys.coordination.all })
        void qc.invalidateQueries({ queryKey: ['audit-logs'] })
        if (doneMessage) toast.success(doneMessage)
        return result
      } catch {
        return undefined
      } finally {
        busyRef.current = false
        setBusy(false)
      }
    },
    [qc],
  )

  return { run, busy }
}
