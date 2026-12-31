import { useSyncExternalStore } from 'react'

import type { DirectLine } from './direct-order'

/**
 * Phần MỚI chưa có chỗ lưu trên máy chủ (yêu cầu của chủ dự án ngày 30/12/2026): giữ tạm trong trình duyệt để xem trước giao
 * diện trên màn thật. Mỗi mục ở đây là một việc của máy chủ khi làm thật; mọi số liệu khác vẫn đọc và ghi máy chủ.
 */
export interface DateChange { at: string; from: string; to: string; why: string }
export interface LineDates { ready?: string; expected?: string; log: DateChange[] }
export type ApprovalLevel = 'export' | 'full'
export interface LocalFile { id: string; name: string; kind: 'video' | 'file'; mb: number }
export type TestStatus = 'Chờ nhận mẫu' | 'Đang test' | 'Đã có kết quả' | 'Đã hủy'
export interface SampleTest {
  receiptId: number; orderId: number; lineId: number; code: string; orderCode: string; processor: string; product: string; lot: string; qty: string; sentAt: string
  status: TestStatus; receivedAt: string; tester: string; deliverAnyway: boolean; customer: string; note: string; files: LocalFile[]; history: { at: string; text: string }[]
}
/** Chuyến giao từ kho công ty tới thương hiệu; máy chủ chưa có loại phiếu kho này. */
export interface BrandTrip { id: string; orderId: number; lineId: number; date: string; qty: number; lot: string; vehicle: string; driver: string; /** Kho công ty đã xuất hàng; bản cũ chưa ghi. */ site?: string }
/** Chuyến chuyển giữa hai kho công ty: phiếu chuyển kho thật của phân hệ Kho, ở đây chỉ nhớ phiếu nào của lô nào. */
export interface SiteMove { docId: number; code: string; orderId: number; lineId: number; date: string; qty: number; lot: string; from: string; to: string }
/** `basis` theo `BOM_WASTE_BASIS_CODE`; `role` là loại vật tư được cộng, trống là làm thêm thành phẩm. */
export interface ExtraItem { name: string; qty: number; basis: number; role: number | null }
export interface Additions {
  dates: Record<number, LineDates>
  levels: Record<string, ApprovalLevel>
  dueDays: Record<string, number>
  vat: Record<number, number>
  tests: Record<number, SampleTest>
  brandTrips: BrandTrip[]
  siteMoves: SiteMove[]
  lineBom: Record<string, number>
  /** Khoản cộng thêm khi tính vật tư (khuyến mãi, hao hụt) của từng dòng yêu cầu, dòng đơn. */
  lineExtras: Record<string, ExtraItem[]>
  files: Record<number, LocalFile[]>
  /** Phần riêng của sản phẩm lên đơn trực tiếp, theo mã dòng đơn; thương hiệu của đơn trực tiếp, theo mã đơn. */
  direct: Record<number, DirectLine>
  orderBrand: Record<number, string>
}
const EMPTY: Additions = { dates: {}, levels: {}, dueDays: {}, vat: {}, tests: {}, brandTrips: [], siteMoves: [], lineBom: {}, lineExtras: {}, files: {}, direct: {}, orderBrand: {} }
const KEY = 'production_additions_v2'
function load(): Additions {
  try {
    return { ...EMPTY, ...(JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<Additions>) }
  } catch {
    return EMPTY
  }
}
let state = load()
const listeners = new Set<() => void>()
export const readAdditions = () => state
export const useAdditions = () => useSyncExternalStore((fn) => { listeners.add(fn); return () => listeners.delete(fn) }, () => state)
export function updateAdditions(change: (draft: Additions) => void) {
  const draft = structuredClone(state)
  change(draft)
  state = draft
  try { localStorage.setItem(KEY, JSON.stringify(state)) } catch { /* trình duyệt chặn bộ nhớ thì chỉ giữ tới khi tải lại */ }
  listeners.forEach((fn) => fn())
}

/** Bộ mẫu của máy thử (tệp do script nạp dữ liệu đặt cạnh bản dựng): nạp lại khi dữ liệu mẫu được làm mới, máy khác không có tệp thì thôi. */
const STAMP = `${KEY}_stamp`
if (typeof window !== 'undefined' && import.meta.env.MODE !== 'test') {
  void fetch('/demo-additions.json').then((response) => response.json()).then(({ stamp, ...data }: Partial<Additions> & { stamp: string }) => {
    if (!stamp || localStorage.getItem(STAMP) === stamp) return
    localStorage.setItem(STAMP, stamp)
    state = EMPTY
    updateAdditions((draft) => Object.assign(draft, data))
  }).catch(() => undefined)
}

/** Tệp chọn trên máy, chỉ sống tới khi tải lại trang. */
export const localFileUrls = new Map<string, string>()
export const nowIso = () => new Date().toISOString()
export const DEFAULT_DUE_DAYS = 2
export const SOON_HOURS = 12

export function spanText(hours: number) {
  const total = Math.round(Math.abs(hours))
  const days = Math.floor(total / 24)
  return [days ? `${days} ngày` : '', total % 24 || !days ? `${total % 24} giờ` : ''].filter(Boolean).join(' ')
}
export const dayGap = (from: string, to: string) => Math.round((new Date(to.slice(0, 10)).getTime() - new Date(from.slice(0, 10)).getTime()) / 864e5)

/** Ngày của một dòng: chưa ghi riêng thì theo ngày chung đang lưu của đơn. */
export function lineDate(store: Additions, lineId: number, field: 'ready' | 'expected', shared: string | null | undefined): string {
  return store.dates[lineId]?.[field] ?? shared ?? ''
}
export const testCode = (receiptId: number) => `YCT${String(receiptId).padStart(5, '0')}`
