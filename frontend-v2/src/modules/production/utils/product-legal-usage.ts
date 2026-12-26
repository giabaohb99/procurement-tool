import { ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import { stripDiacritics } from '@/shared/utils/vn-text'
import type { Product } from '../types/product'

type LegalUsageSource = Pick<Product, 'item_role' | 'item_group' | 'legal_name_id' | 'legal_name' | 'legal_status'>

/** Bao bì có in chữ: phân loại chứa một trong các chữ này thì mang tên đăng ký. Xét TRƯỚC nhóm trơn, vì *Nhãn Thùng* chứa cả hai. */
const PRINTED_NOUNS: readonly [pattern: RegExp, noun: string][] = [
  [/\bnhan\b/, 'Nhãn'],
  [/\bhop\b/, 'Hộp'],
  [/\btem\b/, 'Tem'],
  [/\btui\b/, 'Túi'],
  [/\bbao\b(?! bi\b)/, 'Bao'],
  [/\bndt\b/, 'NDT'],
]

/** Bao bì trơn, không in tên. Khai rõ từng loại: phân loại lạ thì KHÔNG đoán, vẫn hiện phần Pháp lý. */
const PLAIN_PACKAGING = /\b(chai|nap|thung|can|xo|coc|lon|seal|bon|bang keo|mang co)\b/

export interface ProductLegalUsage {
  /** Loại hàng này có cần tên pháp lý không. */
  isNeeded: boolean
  /** Thành phẩm chưa gắn tên là việc phải làm, nên tô màu nhắc. */
  isMissing: boolean
  /** Nhãn đứng ngay trên tên, đọc liền thành câu: *Nhãn này in tên* / ABASBA 50EC. */
  nameLabel: string
  emptyTitle: string
  emptyDetail: string
  /** Dòng ngắn cạnh chữ *Pháp lý* khi thẻ đang gập. */
  summary: string
}

const EMPTY_TITLE = 'Chưa gắn tên pháp lý'

/** Cùng một tên pháp lý nhưng mỗi loại hàng dùng một kiểu: chai thuốc mang tên, nhãn in tên, ruột làm theo tên, nắp chai thì không cần (duoc-CR-913). */
export function describeLegalUsage(product: LegalUsageSource): ProductLegalUsage {
  const name = product.legal_name_id ? product.legal_name || 'đã gắn' : null
  const base = { isNeeded: true, isMissing: false, emptyTitle: EMPTY_TITLE }
  const group = stripDiacritics(product.item_group ?? '').toLowerCase()

  if (product.item_role === ITEM_ROLE_CODE.FINISHED) {
    return {
      ...base,
      isMissing: !name,
      nameLabel: 'Tên đăng ký trên giấy tờ',
      emptyTitle: 'Chưa gắn tên pháp lý, cần bổ sung',
      emptyDetail: 'Gắn tên đăng ký của sản phẩm để máy theo dõi được hạn giấy tờ.',
      summary: name ?? 'Chưa gắn tên, cần bổ sung',
    }
  }
  if (product.item_role === ITEM_ROLE_CODE.SEMI_FINISHED) {
    return {
      ...base,
      nameLabel: 'Ruột này làm theo tên',
      emptyDetail: 'Ruột làm theo tên đăng ký nào thì gắn tên đó, để máy theo dõi được hạn giấy tờ.',
      summary: name ? `Làm theo tên ${name}` : 'Chưa gắn tên',
    }
  }
  const printed = product.item_role === ITEM_ROLE_CODE.PACKAGING ? PRINTED_NOUNS.find(([pattern]) => pattern.test(group)) : undefined
  if (printed) {
    const noun = printed[1]
    return {
      ...base,
      nameLabel: `${noun} này in tên`,
      emptyDetail: `${noun} có in tên đăng ký thì gắn tên đó, để máy theo dõi được hạn giấy tờ. Không in tên nào thì bỏ qua.`,
      summary: name ? `In tên ${name}` : 'Chưa gắn tên',
    }
  }
  const isPlain =
    product.item_role === ITEM_ROLE_CODE.MATERIAL ||
    product.item_role === ITEM_ROLE_CODE.FEE_SERVICE ||
    (product.item_role === ITEM_ROLE_CODE.PACKAGING && PLAIN_PACKAGING.test(group))
  return {
    ...base,
    isNeeded: !isPlain,
    nameLabel: 'Tên đăng ký trên giấy tờ',
    emptyDetail: isPlain ? 'Loại hàng này thường không cần tên pháp lý.' : 'Gắn tên đăng ký của sản phẩm thì máy mới theo dõi được hạn giấy tờ.',
    summary: name ?? 'Chưa gắn tên',
  }
}

/** Hàng không cần tên thì ẩn phần Pháp lý, TRỪ khi đã lỡ gắn tên hoặc đã có người đánh dấu: giấu đi thì không ai thấy mà gỡ. */
export function hasLegalSection(product: LegalUsageSource): boolean {
  return describeLegalUsage(product).isNeeded || Boolean(product.legal_name_id) || Boolean(product.legal_status)
}
