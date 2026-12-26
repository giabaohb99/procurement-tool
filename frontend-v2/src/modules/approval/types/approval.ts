/**
 * BỘ MÁY PHÊ DUYỆT DÙNG CHUNG (phase 3, nhóm I).
 *
 * Không thuộc phân hệ nào: cùng một bộ máy chạy cho văn bản, YCMH, ĐMH, khảo
 * sát, YCBG, YCTT. Vì thế mọi thứ ở đây nói bằng `entity` + `entity_id` chứ
 * không nhắc tên một loại chứng từ cụ thể nào.
 *
 * ⚠️ Nhãn tiếng Việt do BACKEND cấp (`*_label`), giao diện không chép cứng —
 * thêm một trạng thái mà quên sửa một trong hai chỗ thì màn hình hiện số thô.
 */

export const INSTANCE_STATUS = {
  running: 1,
  approved: 2,
  rejected: 3,
  returned: 4,
  withdrawn: 5,
  /** Không tìm được người duyệt — phiếu phải hiện ra chứ không được biến mất. */
  blocked: 6,
} as const

export const TASK_STATUS = {
  waiting: 1,
  pending: 2,
  approved: 3,
  rejected: 4,
  /** Tự qua vì trùng người duyệt — KHÁC "đã duyệt", xem `instance_model.py`. */
  skippedDuplicate: 5,
  cancelled: 6,
} as const

/** Việc người duyệt đã bấm — xem `ACTION_LABELS` ở `instance_model.py`. */
export const ACTION = {
  start: 1,
  approve: 2,
  reject: 3,
  return: 4,
  withdraw: 5,
  skipDuplicate: 6,
  reassign: 7,
  comment: 8,
  escalate: 9,
  finish: 10,
} as const

export const NODE_KIND = { approval: 1, cc: 2 } as const
export const MULTI_MODE = { any: 1, all: 2, sequential: 3, quorum: 4 } as const
export const APPROVER_KIND = {
  employee: 1,
  role: 2,
  deptHead: 3,
  levelUp: 4,
  companyRep: 5,
  field: 6,
  /**
   * Trưởng bộ phận của PHÒNG BAN CHỈ ĐỊNH — `approver_ref` là danh sách id
   * phòng ban, ngăn bằng dấu phẩy.
   *
   * Khác `deptHead` ở chỗ nó KHÔNG bám theo phòng của người nộp. Nhờ vậy khai
   * được bước có thật như "đơn nghỉ phép của mọi phòng đều qua trưởng phòng
   * Nhân sự" mà không phải khai đích danh một con người — người đó chuyển việc
   * là luồng trỏ sai mà không có gì báo (CR-159).
   */
  deptHeadOf: 7,
  /**
   * QUẢN LÝ TRỰC TIẾP của người nộp — đọc ô "Quản lý trực tiếp" (`manager_id`) trên hồ
   * sơ nhân sự, không cần `approver_ref`. Hồ sơ chưa gán, hoặc người quản lý đã nghỉ /
   * bị khóa tài khoản, thì backend lùi về trưởng bộ phận người nộp (K3, 01/10/2026).
   */
  directManager: 8,
  /**
   * NGƯỜI CÓ QUYỀN DUYỆT theo màn Phân quyền (duoc-CR-680) — ai giữ vai trò có ô "Duyệt" trên
   * khóa quyền của chính loại chứng từ, trong phạm vi dữ liệu của họ. `approver_ref` do backend
   * tự ghi bằng loại chứng từ của luồng; vai trò `admin` không tính.
   */
  permission: 9,
} as const

/** Một người đang giữ quyền Duyệt — `GET /api/approval-flows/permission-approvers`. */
export interface PermissionApprover {
  employee_id: number
  code: string
  name: string
  roles: { role: string; scope: string; scope_label: string }[]
}
/**
 * ⚠️ `escalate` (đẩy lên cấp trên) **ĐÃ BỎ** (CR-114) — backend không chạy nhánh
 * đó nữa và cũng không trả nó về trong danh sách chọn, nên ô "Khi không tìm được
 * người duyệt" tự mất lựa chọn này. Giữ số 2 ở đây để luồng cũ đã khai giá trị
 * đó vẫn đọc ra nhãn thay vì hiện số thô.
 */
export const ON_NO_APPROVER = { fallback: 1, escalate: 2, block: 3 } as const

export interface ApprovalOption {
  value: number
  label: string
}

export interface ApprovalOptions {
  node_kinds: ApprovalOption[]
  flow_roles: ApprovalOption[]
  approver_kinds: ApprovalOption[]
  multi_modes: ApprovalOption[]
  skip_modes: ApprovalOption[]
  on_no_approver: ApprovalOption[]
  /** Loại chứng từ dùng được cách "Người có quyền duyệt" (duoc-CR-680). Backend cũ chưa gửi → coi như rỗng. */
  permission_approver_entities?: string[]
  /** G1 — cách chạy các nhánh của một chặng: 0 chọn một nhánh theo điều kiện, 1 chạy mọi nhánh cùng lúc. */
  branch_modes?: ApprovalOption[]
}

/** Mã nhánh loại chứng từ đăng ký — `GET /api/approval-flows/branch-codes`. Rỗng = gõ tay. */
export interface ApprovalBranchCode {
  code: string
  label: string
}

export const BRANCH_MODE = { pickOne: 0, all: 1 } as const

export interface ApprovalNode {
  id: number
  flow_id: number
  seq: number
  branch_key: string
  name: string
  node_kind: number
  node_kind_label: string
  flow_role: number
  flow_role_label: string
  approver_kind: number
  approver_kind_label: string
  approver_ref: string
  approver_names: string
  multi_mode: number
  multi_mode_label: string
  quorum_percent: number
  condition: string
  /** Cột chống mất phiếu — không có thì phiếu không khớp nhánh nào sẽ kẹt. */
  is_default_branch: boolean
  skip_duplicate: number
  skip_duplicate_label: string
  sla_hours: number
  fallback_employee_id: number | null
  fallback_name: string
  on_no_approver: number
  on_no_approver_label: string
  /** G1 — cách chạy của CẢ chặng (mọi bước cùng `seq` mang cùng giá trị). Backend cũ chưa gửi → coi như 0. */
  branch_mode?: number
  branch_mode_label?: string
  /** G1 — mã nhánh ổn định, chứng từ nối nhánh với bộ phận bằng mã này. */
  branch_code?: string
}

export interface ApprovalFlow {
  id: number
  entity: string
  code: string
  name: string
  description: string
  /** Tăng mỗi lần sửa. Phiếu đang chạy giữ bản chụp riêng nên không bị ảnh hưởng. */
  version_no: number
  is_active: boolean
  company_id: number | null
  company_name: string
  priority: number
  condition: string
  node_count: number
  /**
   * Số phiếu ĐANG chạy theo luồng này (bao-CR-579). Sửa luồng không đụng tới
   * chúng — mỗi phiếu giữ bản chụp lúc bắt đầu; chỉ phiếu gửi sau đi luồng mới.
   */
  running_count?: number
  /**
   * Câu cảnh báo khi có luồng MẶC ĐỊNH khác cùng bật cho loại chứng từ này —
   * chỉ một trong số đó được chọn, các luồng còn lại nằm im. Rỗng = không trùng.
   */
  duplicate_default_warning: string
  /** G1 — gửi lại sau khi bị trả lại thì giữ kết quả các nhánh đã duyệt. */
  keep_approved_on_resubmit?: boolean
  nodes?: ApprovalNode[]
}

export interface ApprovalTask {
  id: number
  instance_id: number
  node_seq: number
  node_name: string
  order_no: number
  assignee_employee_id: number
  assignee_name: string
  status: number
  status_label: string
  due_at: string | null
  decided_at: string | null
}

/** Một dòng của hộp việc "Chờ tôi duyệt" — kèm sẵn thông tin phiếu để khỏi gọi thêm. */
export interface MyTask extends ApprovalTask {
  entity: string
  entity_id: number
  entity_code: string
  entity_title: string
  started_by_name: string
  instance_status: number
  /** Có giá trị = đang bấm THAY người khác theo ủy quyền. */
  on_behalf_of_id: number | null
  on_behalf_of_name: string
  delegation_id: number | null
  is_overdue: boolean
}

/**
 * Một dòng của "Đã duyệt gần đây" — MỘT quyết định chính tôi đã bấm.
 *
 * Đọc từ dấu vết chứ không từ bảng việc: dấu vết ghi rõ *đã làm gì* (duyệt /
 * trả lại / từ chối) kèm ý kiến, và ghi đúng tên người BẤM nên người bấm thay
 * theo ủy quyền vẫn thấy phiếu mình đã ký.
 */
export interface MyDecision {
  id: number
  instance_id: number
  entity: string
  entity_id: number
  entity_code: string
  entity_title: string
  node_seq: number
  node_name: string
  action: number
  action_label: string
  comment: string
  decided_at: string
  /** Trạng thái CUỐI của phiếu — "tôi đã duyệt" khác "phiếu đã xong". */
  instance_status: number
  instance_status_label: string
  /** Có giá trị = lúc đó tôi bấm THAY người này theo ủy quyền. */
  on_behalf_of_name: string
}

export interface ApprovalAction {
  id: number
  node_seq: number
  node_name: string
  action: number
  action_label: string
  actor_name: string
  on_behalf_of_name: string
  delegation_id: number | null
  comment: string
  created_at: string
  /** Câu đọc được do backend dựng — bản in trên web và bản xuất không lệch chữ. */
  sentence: string
}

export interface ApprovalInstance {
  id: number
  entity: string
  entity_id: number
  entity_code: string
  entity_title: string
  flow_id: number
  flow_version: number
  flow_name: string
  status: number
  status_label: string
  current_seq: number
  started_by_name: string
  /** Mã nhân sự người trình; 0 khi tài khoản trình phiếu chưa gắn hồ sơ nhân sự. */
  started_by_employee_id: number
  started_at: string | null
  finished_at: string | null
  finish_reason: string
  tasks?: ApprovalTask[]
  actions?: ApprovalAction[]
  steps?: { seq: number; name: string; branch_key: string }[]
}

export interface ApprovalTrail {
  instance: ApprovalInstance
  lines: ApprovalAction[]
  tasks: ApprovalTask[]
}

/** Người duyệt DỰ KIẾN của một chặng chưa mở. */
export interface ApprovalUpcomingApprover {
  employee_id: number
  name: string
  /** Chức vụ — rỗng nếu hồ sơ chưa khai. */
  position: string
}

/**
 * Một chặng CHƯA TỚI LƯỢT của phiên đang chạy (`GET /api/approvals/{id}/upcoming`).
 * Backend tính bằng cùng vòng lặp với màn xem trước người duyệt dự kiến
 * (`preview_service.walk_stages`), nên vẫn chỉ là DỰ KIẾN tới lúc chặng mở thật.
 */
export interface ApprovalUpcomingStage {
  seq: number
  name: string
  /** Câu quy tắc khai trong luồng, vd "Theo vai trò: Trưởng phòng Nhân sự". */
  rule_label: string
  approvers: ApprovalUpcomingApprover[]
  /** `true` = `approvers` là người DỰ PHÒNG vì quy tắc gốc không ra ai. */
  fallback_used: boolean
  /** Ghi chú thêm, vd chặng sẽ tự qua vì trùng người ở chặng trước. */
  note: string
  /** Khác rỗng = chặng không có ai duyệt, phiếu sẽ DỪNG ở đó. */
  unresolved_reason: string
}

export interface ApprovalSwitch {
  entity: string
  is_enabled: boolean
  note: string
}

export interface Delegation {
  id: number
  from_employee_id: number
  from_name: string
  to_employee_id: number
  to_name: string
  entity: string
  from_date: string
  to_date: string
  is_active: boolean
  reason: string
}
