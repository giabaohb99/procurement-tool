/**
 * Lựa chọn của ô Người nghỉ. Danh bạ lọc theo phạm vi người xem (và chỉ người đang làm), nên người nghỉ đang chọn có thể
 * không nằm trong đó, ví dụ đơn NP013 người lập DEMONV: ô chọn không khớp lựa chọn nào thì hiện mã thô "260" (Agent 4 soát
 * dev 28/12). Khi thiếu thì thêm một lựa chọn cho đúng người đang chọn, tên lấy từ ô vừa chọn, từ đơn (máy chủ trả
 * `employee_name`) hoặc hồ sơ của chính mình; không có tên nào thì ghi "Nhân sự #id" thay cho mã trơn.
 */
export function takerOptions(
  employees: { id: number; full_name: string; code: string }[],
  takerId: number,
  names: { picked?: string; request?: string; self?: string },
) {
  const options = employees.map((e) => ({ value: String(e.id), label: `${e.full_name} (${e.code})` }))
  if (!takerId || employees.some((e) => e.id === takerId)) return options
  const name = names.picked || names.request || names.self || `Nhân sự #${takerId}`
  return [{ value: String(takerId), label: name }, ...options]
}
