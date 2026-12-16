import { appRoutes } from '@/shared/constants/app-routes'

/** Nhãn tiếng Việt của đối tượng ghi nhật ký (khóa `entity` của dòng nhật ký). */
export const ENTITY_LABELS: Record<string, string> = {
  product: 'Sản phẩm & Vật tư',
  contract: 'Hợp đồng',
  supplier: 'Nhà cung cấp',
  purchase_request: 'Yêu cầu mua hàng',
  purchase_order: 'Đơn mua hàng',
  payable: 'Công nợ',
  payment_request: 'Yêu cầu thanh toán',
  user: 'Tài khoản người dùng',
  role: 'Vai trò',
  setting: 'Cấu hình hệ thống',
  document: 'Văn bản',
  ticket: 'Phiếu hỗ trợ',
  backup: 'Sao lưu CSDL',
  employee: 'Nhân sự',
  company: 'Công ty',
  department: 'Phòng ban',
  //  duoc-CR-824 (đợt 3b, B15): nhật ký của phân hệ Sản xuất. Cặp mã nhà cung cấp ghi dưới đối tượng `product`.
  bom: 'Định mức',
  legal_name: 'Tên pháp lý',
  legal_document: 'Giấy tờ pháp lý',
}

/** Đường mở bản ghi của đối tượng, nhận id của dòng nhật ký. Đối tượng không có ở đây thì không có nút mở. */
export const ENTITY_ROUTES: Record<string, (id: number) => string> = {
  product: (id) => `/production/products/${id}`,
  contract: (id) => `/production/contracts/${id}`,
  supplier: (id) => `/production/suppliers/${id}`,
  purchase_request: (id) => `/procurement/purchase-requests/${id}`,
  purchase_order: (id) => `/procurement/purchase-orders/${id}`,
  ticket: (id) => `/support/tickets/${id}`,
  employee: (id) => `/hr/employees/${id}`,
  company: (id) => `/hr/companies/${id}`,
  department: (id) => `/hr/departments/${id}`,
  bom: (id) => appRoutes.production.bomDetail(id),
  legal_name: (id) => appRoutes.production.legalNameDetail(id),
}
