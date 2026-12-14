import { apiGet } from '@/core/api'

/** Một mục căn cứ chụp lúc quyết: nhãn → giá trị (đã đổi về chữ ở máy chủ). */
export interface DecisionEvidenceItem {
  label: string
  value: string
}

export interface DecisionFile {
  link_id: number
  filename: string
  content_type: string
  size: number
}

/** Một dòng sổ vết quyết định — `GET /api/<phiếu>/{id}/decisions` (kế hoạch 261128 P1 mục 1.6). */
export interface DecisionEntry {
  id: number
  doc_code: string
  /** Mã `DECISION_ACTION` (sinh từ `app/core/decision_codes.py`). */
  action: number
  action_label: string
  actor_user_id: number
  actor_name: string
  /** Chức vụ · phòng ban; các vai trò phân quyền — chụp lúc quyết, không đổi theo hồ sơ sau này. */
  actor_role_label: string
  on_behalf_of: number
  created_at: string | null
  audit_log_id: number
  evidence: DecisionEvidenceItem[]
  reason: string
  /** Khác 0 khi dòng này sửa sai một dòng trước (dòng cũ giữ nguyên). */
  corrects_id: number
  files: DecisionFile[]
}

export const decisionApi = {
  /** `apiPath` là gốc API của phiếu cha, vd `/api/supplier-item-maps`. */
  list: (apiPath: string, id: number) => apiGet<DecisionEntry[]>(`${apiPath}/${id}/decisions`),
}
