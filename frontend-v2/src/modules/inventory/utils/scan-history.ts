/** Các mã vừa quét trong phiên làm việc của tab này (duoc-CR-906), mới nhất trước. */
export interface ScanHistoryItem {
  code: string
  name: string
}

const STORAGE_KEY = 'stock-scan-history'
const MAX_ITEMS = 10

export function readScanHistory(): ScanHistoryItem[] {
  try {
    const saved: unknown = JSON.parse(sessionStorage.getItem(STORAGE_KEY) ?? '[]')
    if (!Array.isArray(saved)) return []
    return saved.filter((item): item is ScanHistoryItem => typeof item?.code === 'string' && typeof item?.name === 'string').slice(0, MAX_ITEMS)
  } catch {
    //  Trình duyệt chặn bộ nhớ, hoặc dữ liệu hỏng: coi như chưa quét gì.
    return []
  }
}

export function addScanHistory({ code, name }: ScanHistoryItem): void {
  const next = [{ code, name }, ...readScanHistory().filter((item) => item.code !== code)].slice(0, MAX_ITEMS)
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(next))
  } catch {
    //  Không lưu được thì chỉ mất danh sách vừa quét.
  }
}
