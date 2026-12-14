/**
 * Bộ đo thuần của phiên xem công thức (duoc-CR-818): không React, không hẹn giờ, đồng hồ truyền vào (giao diện truyền
 * `performance.now()` nên đổi giờ máy không ảnh hưởng). Hai số cộng dồn:
 * - *hiện trên màn* (`visibleMs`): tab đang hiện;
 * - *chủ động* (`activeMs`): tab hiện, cửa sổ có tiêu điểm, và chỉ tính tới `lần thao tác cuối + idleMs`.
 * Mọi sự kiện gọi `advance(now())` TRƯỚC khi đổi trạng thái để khoảng vừa qua được tính theo trạng thái cũ.
 */

/** Khớp trần mỗi lần gửi của máy chủ (`MAX_DELTA_MS`). */
export const MAX_DELTA_MS = 120_000
export const DEFAULT_IDLE_MS = 120_000

export interface FormulaViewMeter {
  setVisible(visible: boolean): void
  setFocused(focused: boolean): void
  /** Có thao tác chuột, phím, cuộn, chạm. */
  markInput(): void
  setIdleMs(idleMs: number): void
  /** Lấy phần đo từ lần lấy trước (làm tròn, kẹp `MAX_DELTA_MS`, phần dư giữ lại) rồi đặt về 0. */
  takeDelta(): { active_ms: number; visible_ms: number }
  /** Trả phần đo về khi máy chủ không nhận. */
  restore(delta: { active_ms: number; visible_ms: number }): void
}

export function createFormulaViewMeter(
  now: () => number,
  initial: { visible: boolean; focused: boolean },
  idleMs = DEFAULT_IDLE_MS,
): FormulaViewMeter {
  let visible = initial.visible
  let focused = initial.focused
  let idle = idleMs
  let cursor = now()
  let lastInputAt = cursor
  let activeMs = 0
  let visibleMs = 0

  function advance() {
    const t = now()
    if (visible) {
      visibleMs += Math.max(0, t - cursor)
      if (focused) activeMs += Math.max(0, Math.min(t, lastInputAt + idle) - cursor)
    }
    cursor = t
  }

  return {
    setVisible(next) {
      advance()
      visible = next
    },
    setFocused(next) {
      advance()
      focused = next
    },
    markInput() {
      advance()
      lastInputAt = cursor
    },
    setIdleMs(next) {
      advance()
      idle = next
    },
    takeDelta() {
      advance()
      const visibleOut = Math.min(MAX_DELTA_MS, Math.round(visibleMs))
      const activeOut = Math.min(visibleOut, Math.round(activeMs))
      visibleMs -= visibleOut
      activeMs = Math.max(0, activeMs - activeOut)
      return { active_ms: activeOut, visible_ms: visibleOut }
    },
    restore(delta) {
      activeMs += delta.active_ms
      visibleMs += delta.visible_ms
    },
  }
}
