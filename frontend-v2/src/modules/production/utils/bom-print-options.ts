/**
 * Lựa chọn của phiếu in một bản định mức (duoc-CR-824, B04), mang trên đường dẫn của trang in để mở tab mới / tải lại vẫn ra đúng phiếu:
 * `?levels=1|all&qty=<lượng>&title=<tiêu đề>&loss=0`. Mọi giá trị lạ gõ tay đều về mặc định, không gửi lên máy chủ (khỏi ăn 422).
 */
import { appRoutes } from '@/shared/constants/app-routes'
import type { BomPrintLevels } from '../types/bom-print'
import { DECIMAL_PLACES, parseDecimalInput } from './decimal-text'

export const DEFAULT_PRINT_TITLE = 'Phiếu định mức'
export const MAX_PRINT_TITLE = 120
/** Cùng giới hạn `qty` của máy chủ: lớn hơn 0 và tối đa 10^9. */
export const MAX_PRINT_QTY = 1_000_000_000

export interface BomPrintOptions {
  levels: BomPrintLevels
  /** Chuỗi chuẩn (dấu chấm) của lượng cần làm; chỉ dùng khi `levels = 'all'`. */
  qty: string
  title: string
  /** In cột *Hao hụt %* ở phiếu một tầng (mặc định có). */
  showLoss: boolean
}

export const DEFAULT_PRINT_OPTIONS: BomPrintOptions = { levels: '1', qty: '1', title: DEFAULT_PRINT_TITLE, showLoss: true }

/** Kiểm lượng người gõ: trả chuỗi chuẩn hoặc câu lỗi để hiện dưới ô. */
export function parsePrintQty(text: string): { value?: string; error?: string } {
  const parsed = parseDecimalInput(text, DECIMAL_PLACES.qty, true)
  if (parsed.error) return { error: parsed.error }
  if (parsed.value === null) return { error: 'Nhập số lượng cần làm' }
  const n = Number(parsed.value)
  if (!(n > 0) || n > MAX_PRINT_QTY) return { error: 'Số lượng phải lớn hơn 0 và tối đa 1.000.000.000' }
  return { value: parsed.value }
}

export function parsePrintOptions(params: URLSearchParams): BomPrintOptions {
  const levels: BomPrintLevels = params.get('levels') === 'all' ? 'all' : '1'
  //  Lượng trên đường dẫn là chuỗi CHUẨN (dấu chấm thập phân, xem `buildPrintUrl`): đổi sang dấu phẩy để 1.234 không bị đọc thành 1234.
  const qty = parsePrintQty((params.get('qty') ?? '').replace('.', ',')).value ?? DEFAULT_PRINT_OPTIONS.qty
  const title = (params.get('title') ?? '').trim().slice(0, MAX_PRINT_TITLE) || DEFAULT_PRINT_TITLE
  return { levels, qty, title, showLoss: params.get('loss') !== '0' }
}

/** Đường dẫn trang in kèm lựa chọn; chỉ ghi phần khác mặc định cho link gọn. */
export function buildPrintUrl(bomId: number, o: BomPrintOptions): string {
  const q = new URLSearchParams()
  if (o.levels === 'all') {
    q.set('levels', 'all')
    q.set('qty', o.qty)
  }
  if (o.title && o.title !== DEFAULT_PRINT_TITLE) q.set('title', o.title.slice(0, MAX_PRINT_TITLE))
  if (!o.showLoss) q.set('loss', '0')
  const qs = q.toString()
  return `${appRoutes.production.bomPrint(bomId)}${qs ? `?${qs}` : ''}`
}
