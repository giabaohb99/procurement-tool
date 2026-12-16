import type { SearchSelectOption } from '@/shared/ui/search-select'

interface CompanyRow {
  id: number
  name: string
  code?: string
  short_name?: string
}

/**
 * Lựa chọn của ô *Công ty* trên phiếu kho. F5 (bấm thử 15/12): hai pháp nhân cùng tên *CÔNG TY TNHH DEGO HOLDING* (tên ngắn
 * DEGO HOLDING và DEGO), ô đã chọn chỉ hiện tên nên không biết mình chọn dòng nào, chọn nhầm là tồn báo 0. Tên trùng thì nhãn
 * kèm MÃ (không có thì id) để thấy ngay trên ô đã chọn; tên không trùng giữ nguyên. Không dùng tên ngắn: soát lại 15/12 thấy
 * hai công ty trùng cả tên ngắn *DEGO Holding*, chỉ mã khác.
 */
export function buildCompanyOptions(companies: readonly CompanyRow[]): SearchSelectOption[] {
  const countByName = new Map<string, number>()
  for (const c of companies) {
    const key = c.name.trim().toLowerCase()
    countByName.set(key, (countByName.get(key) ?? 0) + 1)
  }
  return companies.map((c) => {
    const tag = c.code?.trim() || `id ${c.id}`
    const duplicated = (countByName.get(c.name.trim().toLowerCase()) ?? 0) > 1
    return { value: String(c.id), label: duplicated ? `${c.name} (${tag})` : c.name, hint: c.code }
  })
}
