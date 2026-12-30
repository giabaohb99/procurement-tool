import { useMutation, type DefaultError, type UseMutationOptions } from '@tanstack/react-query'
import { toast } from 'sonner'

import { OFFLINE_SAVE_MESSAGE, OFFLINE_SAVE_TOAST_ID } from '@/core/api'
import { MockApiError } from '../mock/mock-util'

export const OFFLINE_MESSAGE = OFFLINE_SAVE_MESSAGE

/**
 * `useMutation` cho mọi thao tác ghi của Yêu cầu và Đơn hàng sản xuất. Mặc định của TanStack Query là máy đang mất mạng thì
 * TREO lượt ghi, không báo gì: người dùng tưởng đã lưu rồi đóng trang là mất. Ở đây luôn gửi ngay, không tới được
 * máy chủ thì báo; máy chủ có trả lời lỗi thì httpClient và từng hook tự báo câu của nó.
 */
export function useSaveMutation<TData = unknown, TError = DefaultError, TVariables = void, TContext = unknown>(
  options: UseMutationOptions<TData, TError, TVariables, TContext>,
) {
  return useMutation<TData, TError, TVariables, TContext>({
    networkMode: 'always',
    ...options,
    onError: (...args) => {
      const [error] = args
      //  Chỉ lỗi axios không có `response` mới là không tới được máy chủ; lỗi dữ liệu mẫu hay lỗi tự ném thì hook tự báo.
      const axiosError = error as { isAxiosError?: boolean; response?: unknown } | null
      if (!(error instanceof MockApiError) && axiosError?.isAxiosError && !axiosError.response) {
        toast.error(OFFLINE_MESSAGE, { id: OFFLINE_SAVE_TOAST_ID })
      }
      return options.onError?.(...args)
    },
  })
}
