import { toast } from 'sonner'

/** Nhiều câu quá thì chỉ hiện chừng này, câu cuối ghi còn bao nhiêu. */
const MAX_NOTES = 4
/** Lâu hơn câu thường: câu nhắc chỉ hiện một lần, phải kịp đọc. */
const NOTE_DURATION = 12_000

/**
 * Hiện các câu nhắc máy chủ trả kèm việc ĐÃ làm xong (lưu phiếu: `save_warnings`; hủy phiếu: `warnings`; hợp đồng seri mục 8.6).
 * Không chặn gì. Câu lặp chỉ hiện một lần.
 */
export function showServerNotes(notes: readonly string[]) {
  const unique = [...new Set(notes.filter(Boolean))]
  const shown = unique.length > MAX_NOTES ? unique.slice(0, MAX_NOTES - 1) : unique
  for (const note of shown) toast.warning(note, { duration: NOTE_DURATION })
  const rest = unique.length - shown.length
  if (rest > 0) toast.warning(`Còn ${rest} câu nhắc khác`, { duration: NOTE_DURATION })
}
