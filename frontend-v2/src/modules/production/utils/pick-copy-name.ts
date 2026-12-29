import { MAX_WASTE_NAME } from '../components/waste-inline-fields'

const normalizeName = (name: string) => name.trim().replace(/\s+/g, ' ').toLocaleLowerCase('vi')

/** Tên cho khoản nhân bản, chưa trùng khoản nào: *Điện (bản sao)*, *Điện (bản sao 2)*... */
export function pickCopyName(name: string, usedNames: string[]): string {
  const used = new Set(usedNames.map(normalizeName))
  for (let n = 1; ; n += 1) {
    const suffix = n === 1 ? ' (bản sao)' : ` (bản sao ${n})`
    const candidate = name.slice(0, MAX_WASTE_NAME - suffix.length) + suffix
    if (!used.has(normalizeName(candidate))) return candidate
  }
}
