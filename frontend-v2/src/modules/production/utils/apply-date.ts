/**
 * Ngày áp dụng của phân loại hàng lưu dạng CHỮ `dd/mm/yyyy` (dữ liệu từ sheet cũ, bản v1 và tệp xuất đều in thẳng chữ này), còn ô chọn ngày
 * chỉ hiểu `yyyy-mm-dd`. Hai hàm dưới đổi qua lại (duoc-CR-869); chữ lạ thì trả rỗng ở chiều vào ô, giữ nguyên ở chiều hiển thị.
 */
export function applyDateToIso(value: unknown): string {
  const text = String(value ?? '').trim()
  if (/^\d{4}-\d{2}-\d{2}/.test(text)) return text.slice(0, 10)
  const match = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(text)
  return match ? `${match[3]}-${match[2].padStart(2, '0')}-${match[1].padStart(2, '0')}` : ''
}

export function formatApplyDate(value: unknown): string {
  const iso = applyDateToIso(value)
  return iso ? iso.split('-').reverse().join('/') : String(value ?? '').trim()
}
