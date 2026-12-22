/** Phần không phải chữ trong ô tiêu đề của `DataTable`: lề hai bên, và biểu tượng xếp khi cột xếp được (đo trên dev 22/12). */
const HEADER_PADDING = 24
const SORT_ICON_SPACE = 20

/**
 * Bề rộng nhỏ nhất để tiêu đề cột không bị cắt, ước theo số chữ (chữ hoa rộng hơn chữ thường, cỡ chữ của `DataTable`). Dùng cho cột
 * có tiêu đề từ máy chủ hoặc từ tên kho, không biết trước dài bao nhiêu.
 */
export function estimateHeaderWidth(label: string, sortable: boolean): number {
  let text = 0
  for (const char of label) text += char !== char.toLowerCase() ? 11 : 6.8
  return Math.ceil(text) + HEADER_PADDING + (sortable ? SORT_ICON_SPACE : 0)
}
