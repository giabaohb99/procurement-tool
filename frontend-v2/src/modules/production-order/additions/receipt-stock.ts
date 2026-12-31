import type { OrderReceipt } from '../types/production-receipt'
import type { BrandTrip, SiteMove } from './store'

/** Ba chỗ hàng có thể đang nằm, theo đường đi: nơi gia công, kho công ty (Dr. Xanh hoặc kho khác), thương hiệu. */
export type Place = 'processor' | 'company' | 'brand'
export interface Spot { place: Place; site: string; qty: number }
type Row = Pick<OrderReceipt, 'id' | 'order_line_id' | 'kind' | 'posted_qty' | 'lot_no' | 'warehouse_label'>
export interface GoodsInput { items: Row[]; trips: BrandTrip[]; /** Chỉ các phiếu chuyển thủ kho đã xác nhận. */ moves: SiteMove[] }

/** *Kho A / Dùng được -> Kho B / Dùng được* thành tên hai kho; phiếu nhập chỉ có kho đến. */
export function sitesOf(label: string): { from: string; to: string } {
  const names = label.split(' -> ').map((part) => part.split(' / ')[0].trim())
  return names.length > 1 ? { from: names[0], to: names[1] } : { from: '', to: names[0] }
}

const round = (qty: number) => Math.round(qty * 1000) / 1000

/**
 * Hàng của một sản phẩm đang nằm ở đâu, tách theo mã lô (lô nhập trước đứng trước) rồi theo từng kho. Tính theo số đang nằm trong
 * sổ kho như máy chủ: phiếu chưa vào sổ thì chưa có hàng, phiếu đã hủy còn 0. Lần chuyển không ghi lô (hay ghi lệch lô) làm một
 * lô âm thì trừ bớt vào các lô khác ở cùng chỗ, để tổng luôn đúng.
 */
export function lotSpots({ items, trips, moves }: GoodsInput, lineId: number): { lot: string; spots: Spot[] }[] {
  const lots = new Map<string, Map<string, Spot>>()
  const add = (lot: string, place: Place, site: string, qty: number) => {
    if (!lots.has(lot)) lots.set(lot, new Map())
    const spots = lots.get(lot)!
    const key = `${place}|${site}`
    spots.set(key, { place, site, qty: (spots.get(key)?.qty ?? 0) + qty })
  }
  //  Danh sách máy chủ trả mới nhất trước.
  for (const row of [...items].reverse()) {
    if (row.order_line_id !== lineId) continue
    const qty = Number(row.posted_qty)
    const { from, to } = sitesOf(row.warehouse_label)
    if (row.kind <= 3) add(row.lot_no, 'processor', to, qty)
    else {
      const [source, target] = row.kind === 4 ? (['processor', 'company'] as const) : (['company', 'processor'] as const)
      add(row.lot_no, source, from, -qty)
      add(row.lot_no, target, to, qty)
    }
  }
  const mainSite = [...lots.values()].flatMap((spots) => [...spots.values()]).find((spot) => spot.place === 'company')?.site ?? ''
  for (const move of moves) if (move.lineId === lineId) { add(move.lot, 'company', move.from, -move.qty); add(move.lot, 'company', move.to, move.qty) }
  for (const trip of trips) if (trip.lineId === lineId) { add(trip.lot, 'company', trip.site ?? mainSite, -trip.qty); add(trip.lot, 'brand', 'Kho thương hiệu', trip.qty) }

  const debts = new Map<string, number>()
  for (const spots of lots.values()) for (const [key, spot] of spots) if (spot.qty < 0) debts.set(key, (debts.get(key) ?? 0) - spot.qty)
  return [...lots].map(([lot, spots]) => ({
    lot,
    spots: [...spots].flatMap(([key, spot]) => {
      if (spot.qty <= 0) return []
      const used = Math.min(spot.qty, debts.get(key) ?? 0)
      debts.set(key, (debts.get(key) ?? 0) - used)
      const qty = round(spot.qty - used)
      return qty > 0 ? [{ ...spot, qty }] : []
    }),
  }))
}

/** Tổng của một sản phẩm ở từng kho, gộp mọi lô. */
export function siteTotals(input: GoodsInput, lineId: number): Spot[] {
  const total = new Map<string, Spot>()
  for (const spot of lotSpots(input, lineId).flatMap((lot) => lot.spots)) {
    const key = `${spot.place}|${spot.site}`
    total.set(key, { ...spot, qty: round(spot.qty + (total.get(key)?.qty ?? 0)) })
  }
  return [...total.values()]
}
export const placeTotal = (spots: Spot[], place: Place) => round(spots.filter((spot) => spot.place === place).reduce((sum, spot) => sum + spot.qty, 0))
