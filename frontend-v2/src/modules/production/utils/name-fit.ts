import { stripDiacritics } from '@/shared/utils/vn-text'

const toWords = (text: string) => stripDiacritics(text).split(/[^a-z0-9]+/).filter(Boolean)

/** Tên hàng chứa trọn tên mục thì hợp nhất (tên dài hơn là sát hơn); chỉ trùng chữ đầu (*chai*, *nắp*) thì xếp theo số chữ trùng. */
function scoreFit(productWords: string[], words: string[]): number {
  const [family] = words
  if (family === undefined || !productWords.includes(family)) return 0
  if (` ${productWords.join(' ')} `.includes(` ${words.join(' ')} `)) return 100 + words.join(' ').length
  return words.filter((word) => productWords.includes(word)).length
}

/** Hợp với tên hàng đứng trước, rồi mỗi họ (chai, nắp, nhãn, thùng) một mục, để mấy thẻ đầu không toàn một họ. Bằng nhau thì giữ thứ tự cũ. */
export function sortByNameFit<T extends { name: string }>(items: readonly T[], productName: string): T[] {
  const productWords = toWords(productName)
  const rows = items
    .map((item) => ({ item, words: toWords(item.name) }))
    .map((row) => ({ ...row, score: scoreFit(productWords, row.words) }))
    .sort((a, b) => b.score - a.score)
  const isLead = (row: (typeof rows)[number]) => row.score > 0 || rows.find((r) => r.words[0] === row.words[0]) === row
  return [...rows.filter(isLead), ...rows.filter((row) => !isLead(row))].map((row) => row.item)
}
