/** Thời gian tối đa còn căn lại vị trí sau khi cuộn: nội dung nạp dần (bảng, biểu mẫu) đẩy phần tử đi chỗ khác. */
const SETTLE_MS = 2000

/** So bằng `===` chứ không `instanceof Window`: `Window` của jsdom khác `window`. */
function isWindow(target: HTMLElement | Window): target is Window {
  return target === window
}

/** Khung cuộn gần nhất của một phần tử (khung `<main>` của bố cục); không có thì cửa sổ. */
export function getScrollParent(el: HTMLElement | null): HTMLElement | Window {
  for (let node = el?.parentElement ?? null; node; node = node.parentElement) {
    const overflowY = getComputedStyle(node).overflowY
    if (overflowY === 'auto' || overflowY === 'scroll') return node
  }
  return window
}

/** Cuộn khung chứa `el` để mép trên của `el` nằm dưới đỉnh khung đúng `offset` px (chừa thanh dính). */
function alignToTop(el: HTMLElement, offset: number) {
  //  KHÔNG dùng `scrollIntoView`: khung trong hết đường cuộn thì trình duyệt đẩy phần dư sang khung ngoài, trượt cả ứng dụng.
  const scroller = getScrollParent(el)
  const top = isWindow(scroller) ? 0 : scroller.getBoundingClientRect().top
  const current = isWindow(scroller) ? window.scrollY : scroller.scrollTop
  if (typeof scroller.scrollTo !== 'function') return
  scroller.scrollTo({ top: Math.max(0, current + el.getBoundingClientRect().top - top - offset) })
}

/**
 * Cuộn tới `el` rồi căn lại mỗi khi khối cha đổi chiều cao, tối đa hai giây. Người dùng cuộn, chạm hay gõ thì dừng ngay để không
 * giằng màn hình khỏi tay họ. Trả hàm hủy.
 */
export function scrollToElement(el: HTMLElement, offset = 0): () => void {
  alignToTop(el, offset)
  if (typeof ResizeObserver === 'undefined' || !el.parentElement) return () => undefined

  const observer = new ResizeObserver(() => alignToTop(el, offset))
  const events = ['wheel', 'touchstart', 'pointerdown', 'keydown'] as const
  const stop = () => {
    observer.disconnect()
    window.clearTimeout(timer)
    events.forEach((name) => window.removeEventListener(name, stop))
  }
  const timer = window.setTimeout(stop, SETTLE_MS)
  observer.observe(el.parentElement)
  events.forEach((name) => window.addEventListener(name, stop, { passive: true }))
  return stop
}
