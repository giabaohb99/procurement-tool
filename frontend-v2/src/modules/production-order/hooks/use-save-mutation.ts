import { useMutation, type DefaultError, type UseMutationOptions } from '@tanstack/react-query'
import { toast } from 'sonner'

export const OFFLINE_MESSAGE = 'Không kết nối được máy chủ nên chưa lưu. Kiểm tra mạng rồi thử lại.'

/**
 * `useMutation` cho mọi thao tác ghi của Yêu cầu và Đơn hàng sản xuất. Mặc định của TanStack Query là máy đang mất mạng thì
 * TREO lượt ghi, không báo gì: người dùng tưởng ô *Tự lưu* đã lưu rồi đóng trang là mất. Ở đây luôn gửi ngay, không tới được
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
      if (!(error as { response?: unknown } | null)?.response) toast.error(OFFLINE_MESSAGE)
      return options.onError?.(...args)
    },
  })
}
