import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'

import {
  fetchApproverCandidates,
  fetchDraftApproverCandidates,
  type ApproverDocPath,
  type ApproverDraftScope,
} from '../api/approver-candidates-api'

/**
 * bao-CR-499 — danh sách chọn ô "Trưởng phòng phê duyệt". Chứng từ đã lưu hỏi theo id (đúng
 * phạm vi của chính nó); đang lập thì hỏi theo phòng ban / pháp nhân / phòng xử lý trên form.
 * Chỉ gọi khi ô còn chọn được (`enabled`) — phiếu đã duyệt thì ô khóa, không cần danh sách.
 */
export function useApproverCandidates(
  doc: ApproverDocPath,
  id: number,
  scope: ApproverDraftScope,
  enabled: boolean,
) {
  return useQuery({
    //  duoc-CR-803 lượt 7: chứng từ đã lưu cũng hỏi kèm các ô đang sửa — đổi Phòng xử lý là danh sách đổi theo.
    queryKey: queryKeys.procurement.approverCandidates(doc, id, { ...scope }),
    queryFn: () =>
      id ? fetchApproverCandidates(doc, id, scope) : fetchDraftApproverCandidates(doc, scope),
    //  bao-CR-785: đơn tạo thẳng (không YCMH nguồn) chưa có phòng ban vẫn phải hỏi — backend tính theo
    //  người đang lập; trước đây chặn ở đây nên ô báo "Chưa có ai duyệt được" (v1 vẫn hỏi).
    enabled,
    staleTime: 60_000,
  })
}
