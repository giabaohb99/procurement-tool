import { useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import type { ListParams } from '@/shared/types/api'

/**
 * bao-CR-821 — hai ô lọc theo người duyệt dùng chung cho danh sách YCBG · YCMH · ĐMH.
 *
 * - *Duyệt của tôi* (`my_approval`): Tất cả / Chờ tôi duyệt (`pending`, đúng số bóng đỏ menu) / Tôi đã duyệt
 *   (`approved`). Chỉ hiện với người có quyền duyệt chứng từ; người không có quyền thì tham số trên URL bị bỏ qua.
 * - *Trưởng phòng phê duyệt* (`approver_employee_id`): một nhân sự bất kỳ, trong phạm vi xem.
 *
 * Hai ô loại trừ nhau: chọn ô này thì xóa ô kia. *Duyệt của tôi* còn loại trừ ô Trạng thái — mỗi lần đổi là
 * MỘT lượt ghi URL (`useSetUrlParams`), gọi hai setter liền nhau thì lượt sau đè mất lượt trước. Máy chủ nhận cả
 * hai thì vẫn ghép AND, không lỗi.
 */

export const APPROVAL_ALL = 'all'
const ALL = APPROVAL_ALL

export const MY_APPROVAL_PARAM = 'my_approval'
export const APPROVER_PARAM = 'approver_employee_id'
/** Hai tham số này — trang khai vào `preserveParams` và bộ khóa của nút *Xóa lọc*. */
export const APPROVAL_FILTER_KEYS = [MY_APPROVAL_PARAM, APPROVER_PARAM]

/** Link Trang chủ mở danh sách đã lọc *Chờ tôi duyệt*. */
export const MY_PENDING_SEARCH = `?${MY_APPROVAL_PARAM}=pending`

export const MY_APPROVAL_OPTIONS = [
  { value: 'pending', label: 'Chờ tôi duyệt' },
  { value: 'approved', label: 'Tôi đã duyệt' },
]

type ApprovalEntity = 'survey_request' | 'purchase_request' | 'purchase_order'

export function useApprovalListFilters(entity: ApprovalEntity) {
  const { can } = usePermission()
  const canApprove = can(entity, 'approve')
  const [searchParams] = useSearchParams()
  const setUrlParams = useSetUrlParams()

  const myApproval = canApprove ? searchParams.get(MY_APPROVAL_PARAM) || ALL : ALL
  const approverId = searchParams.get(APPROVER_PARAM) || ALL

  const setMyApproval = (next: string) =>
    setUrlParams(
      next === ALL
        ? { [MY_APPROVAL_PARAM]: null }
        : { [MY_APPROVAL_PARAM]: next, [APPROVER_PARAM]: null, status: null },
    )
  const setApprover = (next: string) =>
    setUrlParams(
      next === ALL
        ? { [APPROVER_PARAM]: null }
        : { [APPROVER_PARAM]: next, [MY_APPROVAL_PARAM]: null },
    )
  /** Ô Trạng thái của trang gọi hàm này thay setter riêng: chọn trạng thái thì xóa *Duyệt của tôi*. */
  const setStatus = (next: string) =>
    setUrlParams(next === ALL ? { status: null } : { status: next, [MY_APPROVAL_PARAM]: null })

  /** Ghi hai tham số vào bộ lọc gửi API (cả danh sách lẫn xuất Excel). */
  const applyTo = (params: ListParams) => {
    if (myApproval !== ALL) params[MY_APPROVAL_PARAM] = myApproval
    if (approverId !== ALL) params[APPROVER_PARAM] = Number(approverId)
  }

  return {
    canApprove,
    myApproval,
    approverId,
    setMyApproval,
    setApprover,
    setStatus,
    applyTo,
    /** Số ô đang lọc, cộng vào huy hiệu nút *Bộ lọc*. */
    activeCount: (myApproval !== ALL ? 1 : 0) + (approverId !== ALL ? 1 : 0),
  }
}
