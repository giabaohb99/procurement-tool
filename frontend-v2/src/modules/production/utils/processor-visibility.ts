/**
 * Ai được thấy nơi gia công trong hồ sơ pháp lý (duoc-CR-939), cùng luật với `processor_visibility.py` của máy chủ: có quyền xem *Nơi gia công
 * được phép*, hoặc sửa được pháp lý (lưu phạm vi là gửi lại cả bộ).
 */
export function canSeeProcessors(can: (entity: 'allowed_processor' | 'legal_name', action: 'read' | 'write') => boolean): boolean {
  return can('allowed_processor', 'read') || can('legal_name', 'write')
}
