import type { MockRequest } from '../mock/mock-types'

/**
 * 17 Yêu cầu sản xuất mẫu YCSX00012..28 (mã thật: YCSX + id 5 chữ số), chép từ bản mẫu màn hình 1.1 (hàm `seed`).
 * Chủ tệp: Agent 6 (màn Yêu cầu). Mỗi dòng: [mã hàng, số thùng, ngày cần, nơi gia công mong muốn, ghi chú].
 */
type RawLine = [productCode: string, boxQty: number, needDate: string, wishProcessorId: number, note?: string]

const PRODUCT_ID: Record<string, number> = { 'HH-A': 1, 'HH-B': 2, 'HH-C': 3, 'HH-D': 4, 'HH-E': 5, 'HH-F': 6 }
const BASE = { nhap: 10, choduyet: 20, daduyet: 30, tralai: 60, huy: 70 } as const

function request(
  no: number,
  date: string,
  companyId: number,
  brand: string,
  base: keyof typeof BASE,
  lines: RawLine[],
  reason = '',
): MockRequest {
  const id = no
  return {
    id,
    code: `YCSX000${no}`,
    request_date: date,
    company_id: companyId,
    brand_name: brand,
    owner_id: 1,
    base_status: BASE[base],
    note: '',
    reason,
    lines: lines.map(([code, box, need, wish, note], index) => ({
      id: id * 100 + index + 1,
      line_no: index + 1,
      product_id: PRODUCT_ID[code],
      box_qty: box,
      need_date: need,
      wish_processor_id: wish,
      note: note ?? '',
    })),
  }
}

const X = 'Thương hiệu X'
const Y = 'Thương hiệu Y'

export const REQUEST_FIXTURES: MockRequest[] = [
  request(12, '2026-12-01', 1, X, 'daduyet', [['HH-A', 50, '2026-12-20', 1], ['HH-B', 30, '2026-12-22', 1]]),
  request(13, '2026-12-03', 1, Y, 'daduyet', [['HH-C', 100, '2026-12-15', 2], ['HH-D', 20, '2026-12-18', 2]]),
  request(14, '2026-12-05', 2, X, 'daduyet', [['HH-E', 40, '2026-12-20', 3], ['HH-F', 50, '2026-12-20', 3]]),
  request(15, '2026-12-08', 1, X, 'daduyet', [['HH-A', 20, '2026-12-24', 1], ['HH-C', 30, '2026-12-26', 2]]),
  request(16, '2026-12-10', 2, Y, 'daduyet', [['HH-B', 50, '2026-12-28', 1], ['HH-D', 10, '2026-12-30', 3]]),
  request(17, '2026-12-12', 1, Y, 'daduyet', [['HH-E', 60, '2027-01-05', 2], ['HH-F', 20, '2027-01-05', 1]]),
  request(18, '2026-12-15', 1, X, 'daduyet', [['HH-A', 30, '2027-01-08', 1], ['HH-C', 15, '2027-01-08', 2]]),
  request(19, '2026-12-18', 2, X, 'daduyet', [['HH-B', 20, '2027-01-10', 3], ['HH-D', 30, '2027-01-10', 3]]),
  request(20, '2026-12-19', 1, Y, 'daduyet', [['HH-E', 20, '2027-01-12', 1], ['HH-F', 10, '2027-01-12', 2]]),
  request(21, '2026-12-14', 2, Y, 'daduyet', [['HH-A', 10, '2026-12-22', 1]]),
  request(22, '2026-12-22', 1, X, 'daduyet', [['HH-C', 25, '2027-01-15', 2], ['HH-D', 15, '2027-01-15', 2]]),
  request(23, '2026-12-23', 2, X, 'choduyet', [['HH-B', 40, '2027-01-18', 1, 'Cần hàng trước Tết']]),
  request(24, '2026-12-24', 1, Y, 'nhap', [['HH-A', 15, '2027-01-20', 1], ['HH-E', 5, '2027-01-20', 3]]),
  request(25, '2026-12-20', 2, Y, 'tralai', [['HH-F', 30, '2027-01-10', 3]], 'Ghi rõ ngày cần hàng và quy cách thùng'),
  request(26, '2026-12-16', 1, X, 'huy', [['HH-C', 10, '2027-01-05', 2]], 'Khách đổi kế hoạch'),
  request(27, '2026-12-24', 1, Y, 'daduyet', [['HH-C', 25, '2027-01-20', 2], ['HH-D', 15, '2027-01-20', 2], ['HH-E', 30, '2027-01-22', 2]]),
  request(28, '2026-12-22', 2, X, 'daduyet', [['HH-F', 10, '2027-01-15', 3]]),
]
