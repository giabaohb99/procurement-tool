const FOCUSABLE = 'input:not([disabled]):not([type="hidden"]), button:not([disabled]), select:not([disabled]), textarea:not([disabled])'

/**
 * Chuyển con trỏ sang ô kế sau `cell` trong cùng dòng bảng (hoặc cùng hộp thoại): gõ hay quét xong nhấn Enter là sang ô sau, không
 * cần chuột. Bỏ qua các nút nằm trong chính `cell` và nút không vào bằng phím Tab.
 */
export function focusNextField(cell: HTMLElement): void {
  const scope = cell.closest<HTMLElement>('tr, [role="dialog"]') ?? document.body
  const next = Array.from(scope.querySelectorAll<HTMLElement>(FOCUSABLE)).find(
    (el) => el.tabIndex >= 0 && !cell.contains(el) && Boolean(cell.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING),
  )
  next?.focus()
  if (next instanceof HTMLInputElement) next.select()
}
