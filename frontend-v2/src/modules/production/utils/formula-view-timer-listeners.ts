export interface TimerListeners {
  onInput: () => void
  onVisibility: () => void
  onFocus: () => void
  onBlur: () => void
  onPageHide: () => void
  onPageShow: (e: Event) => void
}

const INPUT_EVENTS = ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart', 'scroll'] as const

/**
 * Gắn mọi trình nghe của bộ đo thời lượng xem công thức (duoc-CR-818) và trả hàm gỡ đối xứng.
 * Trình nghe thao tác đi ở `document` pha bắt, thụ động; chỉ gọi hàm gán số, không `setState`.
 */
export function bindTimerListeners(doc: Document, win: Window, h: TimerListeners): () => void {
  INPUT_EVENTS.forEach((n) => doc.addEventListener(n, h.onInput, { capture: true, passive: true }))
  doc.addEventListener('visibilitychange', h.onVisibility)
  win.addEventListener('focus', h.onFocus)
  win.addEventListener('blur', h.onBlur)
  win.addEventListener('pagehide', h.onPageHide)
  win.addEventListener('pageshow', h.onPageShow)
  return () => {
    INPUT_EVENTS.forEach((n) => doc.removeEventListener(n, h.onInput, { capture: true }))
    doc.removeEventListener('visibilitychange', h.onVisibility)
    win.removeEventListener('focus', h.onFocus)
    win.removeEventListener('blur', h.onBlur)
    win.removeEventListener('pagehide', h.onPageHide)
    win.removeEventListener('pageshow', h.onPageShow)
  }
}
