/**
 * Dịch câu 403 kỹ thuật của máy chủ (`core/auth.py`: *Không có quyền: approve stock_doc*) sang câu người dùng đọc được (N6, chạy
 * lại nghiệp vụ kho 15/12: thủ kho bấm Xác nhận gặp đúng chữ máy). Chỉ đổi câu hiển thị; lớp quyền ở máy chủ giữ nguyên.
 */

const PREFIX = 'Không có quyền:'

/** Động từ của hành động; vài cặp entity + hành động có tên riêng trong nghiệp vụ (phiếu kho *xác nhận* chứ không *duyệt*). */
const ACTION_VERBS: Record<string, string> = {
  read: 'xem',
  create: 'lập',
  write: 'sửa',
  delete: 'xóa',
  approve: 'duyệt',
  cancel: 'hủy',
  print: 'in',
  export: 'xuất Excel',
}

const PAIR_PHRASES: Record<string, string> = {
  'approve stock_doc': 'xác nhận phiếu kho',
  'cancel stock_scrap': 'hủy phiếu đã đưa hàng vào kho Hủy',
  'read stock_value': 'xem giá trị kho',
}

/** Tên thường gọi của các mục hay gặp; mục không có ở đây thì câu chỉ nói *mục này*. */
const ENTITY_NAMES: Record<string, string> = {
  stock_doc: 'phiếu kho',
  stock: 'tồn kho',
  stock_value: 'giá trị kho',
  stock_scrap: 'hàng hủy',
  warehouse: 'danh mục kho',
  goods_receipt: 'nhận hàng',
  product: 'mã hàng',
  supplier: 'nhà cung cấp',
  company: 'danh mục công ty',
  purchase_request: 'yêu cầu mua hàng',
  survey: 'phiếu khảo sát',
  survey_request: 'yêu cầu báo giá',
  purchase_order: 'đơn mua hàng',
  payable: 'công nợ',
  payment_request: 'yêu cầu thanh toán',
  contract: 'hợp đồng',
  employee: 'nhân sự',
  role: 'phân quyền',
}

function describePair(action: string, entity: string): string {
  const phrase = PAIR_PHRASES[`${action} ${entity}`]
  if (phrase) return phrase
  const verb = ACTION_VERBS[action] ?? action
  const name = ENTITY_NAMES[entity]
  return name ? `${verb} ${name}` : `${verb} ở mục này`
}

/**
 * Câu 403 của máy chủ thành câu dễ hiểu; câu khác giữ nguyên. Một hoặc nhiều cặp (`approve stock_doc / write stock_doc`) đều
 * dịch; cặp nào không đúng dạng `<hành động> <entity>` thì trả nguyên câu gốc (không đoán bừa).
 */
export function humanizePermissionMessage(message: string): string {
  if (!message.startsWith(PREFIX)) return message
  const pairs = message
    .slice(PREFIX.length)
    .split('/')
    .map((part) => part.trim().split(/\s+/))
  if (!pairs.length || pairs.some((pair) => pair.length !== 2 || !/^[a-z_]+$/.test(pair[0]) || !/^[a-z_]+$/.test(pair[1]))) {
    return message
  }
  const wanted = pairs.map(([action, entity]) => describePair(action, entity)).join(' hoặc ')
  return `Bạn chưa được giao quyền ${wanted}. Nhờ quản trị hệ thống cấp quyền nếu cần.`
}
