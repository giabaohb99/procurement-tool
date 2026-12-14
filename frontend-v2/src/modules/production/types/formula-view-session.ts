/** Kiểu dữ liệu đo thời lượng xem công thức (duoc-CR-818, `/api/formula-view-sessions*`, `/api/formula-view-stats`). */

/** Trả về khi mở phiên; `session_id = null` nghĩa là công tắc đã tắt hoặc bản không có công thức: không đo. */
export interface FormulaViewOpenResult {
  session_id: number | null
  beat_seconds: number
  idle_seconds: number
}

/** Phần đo gửi lên ở mỗi nhịp hoặc lúc đóng (mili giây, đồng hồ đơn điệu của trình duyệt). */
export interface FormulaViewDelta {
  active_ms: number
  visible_ms: number
}

export interface FormulaViewBeatBody extends FormulaViewDelta {
  seq: number
}

/** Kết quả một nhịp / lần đóng sau khi lớp API gộp lỗi: bộ điều khiển không cần biết axios hay fetch. */
export type FormulaViewBeatOutcome =
  | { kind: 'ok'; accepted: boolean; beatCount: number; closed: boolean }
  /** 409 với mã riêng: `closed` (phiên đã đóng), `seq_gap`, `conflict` (kèm số nhịp máy chủ đã nhận). */
  | { kind: 'conflict'; code: 'closed' | 'seq_gap' | 'conflict'; beatCount: number }
  /** 404: phiên không còn hoặc không phải của mình. */
  | { kind: 'gone' }
  /** Mất mạng, 401, 403, 429, 5xx: im lặng, trả phần đo về bộ đo. */
  | { kind: 'error' }

/** Một dòng của `GET /api/formula-view-stats`. */
export interface FormulaViewStatsRow {
  user_id: number
  user_name: string
  sessions: number
  span_seconds: number
  visible_seconds: number
  active_seconds: number
  longest_active_seconds: number
  last_viewed_at: string | null
  silent_sessions: number
  unmeasured_views: number
}

export interface FormulaViewStats {
  items: FormulaViewStatsRow[]
  period_days: number
}
