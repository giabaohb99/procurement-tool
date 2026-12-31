import { updateAdditions } from './store'

/** Tỉ lệ trên hồ sơ nơi gia công (`'0.08'`) ra phần trăm (8). */
export const vatPercent = (rate: string | null | undefined) => Math.round(Number(rate ?? 0) * 10000) / 100

/**
 * Gửi duyệt thì chốt thuế suất vào đơn: luật đổi, hồ sơ nơi gia công đổi sau này thì đơn đã gửi vẫn giữ số cũ. Đã gõ riêng thì giữ
 * số đã gõ. `rate` là `undefined` khi người gửi không xem được đơn giá, lúc đó không biết số nên không chốt.
 */
export function keepVatOnSubmit(orderId: number, rate: string | null | undefined) {
  if (rate === undefined) return
  updateAdditions((draft) => { draft.vat[orderId] ??= vatPercent(rate) })
}
