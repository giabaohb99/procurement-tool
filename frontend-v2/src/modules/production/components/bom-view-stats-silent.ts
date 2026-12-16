import type { FormulaViewStatsRow } from '../types/formula-view-session'

/** Lượt mở bản không có số đo (cộng phiên rỗng với lượt xem không phiên). */
export const silentOf = (r: FormulaViewStatsRow) => r.silent_sessions + r.unmeasured_views

export const SILENT_HINT =
  'Lượt mở bản không có số đo: phiên rỗng (đóng ngay hoặc không gửi số đo), hoặc mở qua in, xuất, tính vật tư, tra ngược, hoặc trình duyệt chặn đo. Là tín hiệu để hỏi lại, không phải kết luận.'
