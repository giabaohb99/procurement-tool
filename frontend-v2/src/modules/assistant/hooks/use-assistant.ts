import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'
import { assistantApi } from '../api/assistant-api'
import type { ChatRequest, ConversationDetail } from '../types/assistant'
import type { UpdateOffer } from '../utils/reply-offers'

/** Nhà cung cấp + model mặc định. Gần như bất biến trong phiên nên không tự nạp lại. */
export function useProviders() {
  return useQuery({
    queryKey: queryKeys.assistant.providers(),
    queryFn: () => assistantApi.providers(),
    staleTime: Infinity,
    // Bật/tắt trợ lý trả 403; đừng thử lại vô ích rồi mới hiện thông báo.
    retry: false,
  })
}

/**
 * Danh sách hội thoại của chính người dùng (server xếp mới trước).
 * `enabled`: bong bóng chat chỉ nạp khi người dùng MỞ nó — đừng gọi ngầm ở mọi trang.
 */
export function useConversations(options: { enabled?: boolean } = {}) {
  return useQuery({
    queryKey: queryKeys.assistant.conversations(),
    queryFn: () => assistantApi.conversations().then((r) => r.items),
    enabled: options.enabled ?? true,
  })
}

/** Chi tiết một hội thoại kèm tin. `id <= 0` = chưa chọn, không gọi. */
export function useConversation(id: number) {
  return useQuery({
    queryKey: queryKeys.assistant.conversation(id),
    queryFn: () => assistantApi.conversation(id),
    enabled: id > 0,
  })
}

/**
 * Gửi một câu hỏi. Mutation THUẦN — việc nạp lại cache do trang tự lo, vì trang
 * cần nạp xong chi tiết hội thoại TRƯỚC khi bỏ tin đang chờ, kẻo nháy mất câu
 * vừa gửi. Trang gọi bằng `mutateAsync` để điều phối đúng thứ tự.
 */
export function useSendMessage() {
  return useMutation({
    mutationFn: (body: ChatRequest) => assistantApi.chat(body),
  })
}

/** Xóa một hội thoại và làm mới danh sách. */
export function useDeleteConversation() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => assistantApi.remove(id),
    onSuccess: () => {
      void queryClient.invalidateQueries({
        queryKey: queryKeys.assistant.conversations(),
      })
      toast.success('Đã xóa hội thoại')
    },
  })
}

/**
 * Bỏ qua thẻ đề xuất: gỡ phần `proposal` của tin đó trong bộ nhớ đệm ngay (thẻ không nháy lại khi hội thoại nạp lại), rồi báo máy
 * chủ gỡ ở cột `offers`. Tệp báo cáo của cùng tin vẫn giữ. Gọi hỏng thì thôi: thẻ đã ẩn, không báo lỗi (plan 261225 mục 4.4).
 */
export function useDismissOffer() {
  const queryClient = useQueryClient()
  return (offer: UpdateOffer | null | undefined) => {
    if (!offer) return
    const key = queryKeys.assistant.conversation(offer.conversationId)
    const cached = queryClient.getQueryData<ConversationDetail>(key)
    //  Máy chủ cũ không trả `message_id` ở lượt sống: lúc đó tin mang thẻ là tin cuối đã nạp.
    const messageId = offer.messageId ?? cached?.messages.at(-1)?.id
    if (!messageId) return
    if (cached) {
      queryClient.setQueryData<ConversationDetail>(key, {
        ...cached,
        messages: cached.messages.map((m) =>
          m.id === messageId && m.offers
            ? { ...m, offers: m.offers.map(({ proposal: _proposal, ...rest }) => rest) }
            : m,
        ),
      })
    }
    void assistantApi.dismissOffers(messageId).catch(() => {})
  }
}
