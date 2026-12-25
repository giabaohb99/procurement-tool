/**
 * Luật nhận tệp đính kèm chat (CR-204) — kiểm NGAY ở client trước khi tải lên,
 * khớp trần của backend (`app/modules/assistant/attachments.py`): ảnh JPG/PNG/WebP
 * tối đa 5MB, PDF tối đa 10MB, Excel .xlsx tối đa 5MB, tối đa 3 tệp một tin. Backend vẫn kiểm lại theo
 * magic bytes — đây chỉ là chặn sớm cho đỡ tốn một lượt tải vô ích.
 */

export const MAX_ATTACHMENTS = 3

const MB = 1024 * 1024
const IMAGE_LIMIT = 5 * MB
const PDF_LIMIT = 10 * MB
const EXCEL_LIMIT = 5 * MB
export const EXCEL_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
const IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp']

/** Chuỗi accept cho <input type="file"> — đúng 5 loại backend nhận. Kèm đuôi .xlsx vì máy chưa cài Excel không gán kiểu cho tệp. */
export const ACCEPT_ATTACHMENTS = `image/jpeg,image/png,image/webp,application/pdf,${EXCEL_TYPE},.xlsx`

export function isExcelFile(name: string, type: string): boolean {
  return type === EXCEL_TYPE || name.toLowerCase().endsWith('.xlsx')
}

/** Trả thông điệp lỗi tiếng Việt nếu tệp bị từ chối; hợp lệ thì null. */
export function validateAttachment(file: File): string | null {
  if (file.type === 'application/pdf') {
    return file.size > PDF_LIMIT ? `PDF tối đa 10MB — "${file.name}" quá lớn` : null
  }
  if (IMAGE_TYPES.includes(file.type)) {
    return file.size > IMAGE_LIMIT ? `Ảnh tối đa 5MB — "${file.name}" quá lớn` : null
  }
  if (isExcelFile(file.name, file.type)) {
    return file.size > EXCEL_LIMIT ? `Excel tối đa 5MB — "${file.name}" quá lớn` : null
  }
  if (file.name.toLowerCase().endsWith('.xls')) {
    return `"${file.name}" là Excel đời cũ — lưu lại thành .xlsx rồi gửi`
  }
  return `Chỉ nhận ảnh JPG/PNG/WebP, PDF hoặc Excel — "${file.name}" không đúng loại`
}
