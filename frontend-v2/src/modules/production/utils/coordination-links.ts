import { appRoutes } from '@/shared/constants/app-routes'

/** Đường trang lập lệnh gia công từ một dòng đơn sản xuất — trang đọc `line` + `po` để điền sẵn. */
export function outsourceNewFromLine(orderId: number, lineId: number): string {
  return `${appRoutes.production.outsourceOrderNew}?line=${lineId}&po=${orderId}`
}

/**
 * Đọc `?line=&po=` của trang lập lệnh. Số lạ / âm / thiếu đều về 0 (= lệnh không gắn đơn), để trang không gọi API với id rác
 * gõ tay trên thanh địa chỉ.
 */
export function readOutsourceNewParams(search: URLSearchParams): { lineId: number; orderId: number } {
  const toId = (raw: string | null) => {
    const n = Number(raw)
    return Number.isInteger(n) && n > 0 ? n : 0
  }
  const lineId = toId(search.get('line'))
  const orderId = toId(search.get('po'))
  //  Thiếu một trong hai thì coi như không có cả hai: dòng không biết thuộc đơn nào thì không kiểm được phần còn lập lệnh.
  return lineId && orderId ? { lineId, orderId } : { lineId: 0, orderId: 0 }
}
