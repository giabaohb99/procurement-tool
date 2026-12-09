import type { TimelineState } from '@/shared/ui/timeline-item'
import { formatDateTime } from '@/shared/utils/format-date'
import { SEAL_STATUS, type SealApprovalStep, type SealRequest } from '../types/seal-request'

/** Một chặng của phiếu đóng dấu: Tạo phiếu → TBP duyệt → Văn thư đóng dấu. */
export interface SealStage {
  key: string
  title: string
  state: TimelineState
  /** Mốc thời gian đã xảy ra, đã định dạng; rỗng khi chưa tới chặng. */
  time: string
  /** Người thực hiện chặng; rỗng khi chưa biết. */
  actor: string
  /** Nhãn đứng trước tên người ("Người lập", "Chờ duyệt bởi"). Rỗng thì không dựng. */
  actorLabel: string
  /** Lý do phiếu dừng ở chặng này — chỉ có ở chặng `stopped`. */
  reason: string
}

export interface BuildSealStagesOptions {
  /** Đang mở biểu mẫu sửa — xem chú thích `editing` ở đầu hàm. */
  editing?: boolean
  /** Lý do bị từ chối / trả về, moi từ nhật ký (`extractSealStopReason`). */
  stopReason?: string
}

/**
 * Dựng TIẾN TRÌNH của phiếu đóng dấu — *ai lập, ai duyệt, ai đóng dấu*.
 *
 * Thay cho thẻ bốn dòng "TBP duyệt / Duyệt lúc / Văn thư / Hoàn tất lúc": bốn ô
 * đó đọc ra bốn mẩu rời, phiếu mới thì cả bốn là dấu gạch, và người lập không
 * thấy được CHÍNH MÌNH ở đầu chuỗi. Xếp theo chặng thì ô trống thành câu trả lời
 * ("Chờ Trưởng bộ phận duyệt") và thứ tự trước-sau tự nói ra luồng.
 *
 * Hàm THUẦN, không đụng React — bài kiểm chạy thẳng vào luật nghiệp vụ.
 *
 * ⚠️ `editing` = đang mở biểu mẫu sửa. Khi đó tên TBP duyệt của chặng CHƯA duyệt
 * bị bỏ đi: chính ô chọn trong biểu mẫu mới là giá trị thật, bày thêm tên đã lưu
 * ở đây thì đổi ô chọn xong màn hình có hai cái tên cho một vai. Tên của chặng
 * ĐÃ duyệt thì giữ — đó là dấu vết, không phải dự định.
 */
export function buildSealStages(
  request: SealRequest,
  { editing = false, stopReason = '' }: BuildSealStagesOptions = {},
): SealStage[] {
  const s = request.status

  const stages: SealStage[] = [
    {
      key: 'created',
      title: s === SEAL_STATUS.draft ? 'Lập phiếu (nháp)' : 'Lập phiếu',
      state: 'done',
      time: formatDateTime(request.created_at),
      actor: request.requester,
      actorLabel: 'Người lập',
      reason: '',
    },
  ]

  //  Chặng DUYỆT. Trạng thái phiếu là nguồn chính, `approved_at` chỉ là mốc giờ:
  //  phiếu đi qua luồng duyệt nhiều bước được đẩy sang "Đã duyệt" mà không ghi
  //  mốc duyệt một-bước, xem mốc là điều kiện thì phiếu duyệt rồi vẫn hiện "Chờ".
  const approved =
    Boolean(request.approved_at) ||
    s === SEAL_STATUS.approved ||
    s === SEAL_STATUS.completed

  //  duoc-CR-806: phiếu đi LUỒNG NHIỀU BƯỚC thì vẽ đủ từng chặng thật (TBP → Pháp lý
  //  → …) thay cho một dòng "Trưởng bộ phận" cứng — bản cũ bỏ sót chặng Pháp lý nên
  //  người xem tưởng chặng đó là văn thư đóng dấu (phiếu DD869 trên deverp). Nháp thì
  //  phiên cũ đã rút, quay về một dòng chờ duyệt như trước.
  const flowSteps = (s === SEAL_STATUS.draft ? [] : (request.approval_steps ?? [])).filter(
    (step) => step.state !== 'skipped',
  )

  if ((s === SEAL_STATUS.rejected || s === SEAL_STATUS.returned) && flowSteps.length > 0) {
    //  Dừng ở chặng nào thì nói đúng chặng đó; chặng chưa tới bỏ đi (không bao giờ tới).
    const stopped = flowSteps.map((step) => toFlowStage(step, editing)).filter((stage) => stage.state !== 'pending')
    //  Không chặng nào dừng = Văn thư trả / từ chối SAU khi luồng đã duyệt xong — để
    //  nhánh một-dòng bên dưới vẽ dòng dừng (người xử lý là văn thư).
    if (stopped.some((stage) => stage.state === 'stopped')) {
      return [
        ...stages,
        ...stopped.map((stage) => (stage.state === 'stopped' ? { ...stage, reason: stopReason } : stage)),
      ]
    }
  }

  if (s === SEAL_STATUS.rejected || s === SEAL_STATUS.returned) {
    //  Dừng ở đây: hai kết cục này KHÔNG có chặng đóng dấu nào nữa. Giữ lại dòng
    //  "Chờ Văn thư đóng dấu" bên dưới là hứa một việc đã chết.
    stages.push({
      key: 'approve',
      title: s === SEAL_STATUS.rejected ? 'Bị từ chối' : 'Trả về yêu cầu chỉnh sửa',
      state: 'stopped',
      time: formatDateTime(request.approved_at),
      actor: request.approver_name,
      actorLabel: 'Người xử lý',
      reason: stopReason,
    })
    return stages
  }

  if (flowSteps.length > 0) {
    stages.push(...flowSteps.map((step) => toFlowStage(step, editing)))
  } else {
    stages.push({
      key: 'approve',
      title: approved ? 'Trưởng bộ phận đã duyệt' : 'Chờ Trưởng bộ phận duyệt',
      state: approved ? 'done' : 'pending',
      time: formatDateTime(request.approved_at),
      actor: editing && !approved ? '' : request.approver_name,
      actorLabel: approved ? 'Người duyệt' : 'Sẽ trình',
      reason: '',
    })
  }

  const completed = s === SEAL_STATUS.completed || Boolean(request.completed_at)
  //  Chưa đóng dấu thì ghi rõ AI sẽ đóng (bảng Phân công văn thư) — dòng "Chờ Văn thư
  //  đóng dấu" không tên làm người ta đoán sai người phải bấm. Công ty chưa có văn thư
  //  thì nói thẳng ra, đó là lỗi cấu hình khiến phiếu kẹt mãi ở Đã duyệt.
  const clerkNames = (request.stamp_clerk_names ?? []).join(', ')
  const awaitingStamp = s === SEAL_STATUS.pending || s === SEAL_STATUS.approved

  stages.push({
    key: 'stamp',
    title: completed ? 'Văn thư đã đóng dấu' : 'Chờ Văn thư đóng dấu',
    state: completed ? 'done' : 'pending',
    time: formatDateTime(request.completed_at),
    actor: completed
      ? request.completed_by_name
      : awaitingStamp
        ? clerkNames || 'Chưa phân công văn thư cho công ty này'
        : '',
    actorLabel: completed ? 'Văn thư' : 'Sẽ đóng dấu',
    reason: '',
  })

  //  Phiếu ĐÃ HỦY: bỏ những chặng chưa tới lượt (không bao giờ tới nữa), giữ
  //  nguyên dấu vết của chặng đã xong rồi đóng bằng một dòng dừng.
  if (s === SEAL_STATUS.cancelled) {
    return [
      ...stages.filter((stage) => stage.state !== 'pending'),
      {
        key: 'cancel',
        title: 'Đã hủy phiếu',
        state: 'stopped',
        time: '',
        actor: '',
        actorLabel: '',
        reason: stopReason,
      },
    ]
  }

  return stages
}

/** Một chặng của luồng nhiều bước → một dòng Tiến trình. */
function toFlowStage(step: SealApprovalStep, editing: boolean): SealStage {
  const names = step.assignee_names.join(', ')
  const base = { key: `flow-${step.seq}`, time: '', reason: '' }
  if (step.state === 'done') {
    return {
      ...base,
      title: `${step.name} — đã duyệt`,
      state: 'done',
      time: formatDateTime(step.decided_at),
      actor: names,
      actorLabel: 'Người duyệt',
    }
  }
  if (step.state === 'rejected' || step.state === 'returned') {
    return {
      ...base,
      title: `${step.name} — ${step.state === 'rejected' ? 'từ chối' : 'trả về'}`,
      state: 'stopped',
      time: formatDateTime(step.decided_at),
      actor: names,
      actorLabel: 'Người xử lý',
    }
  }
  //  Đang chờ / chưa tới / đã hủy theo phiếu: đều là "chưa xong". Đang sửa phiếu thì bỏ
  //  tên người chờ — lưu xong là trình lại, người được giao có thể đổi.
  const waiting = step.state === 'current'
  return {
    ...base,
    title: waiting ? `${step.name} — đang chờ` : step.name,
    state: 'pending',
    actor: waiting && !editing ? names : '',
    actorLabel: waiting ? 'Đang chờ' : '',
  }
}
