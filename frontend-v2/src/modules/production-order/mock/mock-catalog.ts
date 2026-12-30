import type { MockNamed, MockProduct } from './mock-types'

/**
 * Danh mục giả cho dữ liệu mẫu, chép từ bản mẫu màn hình 1.1. Không tên khách hàng, tên người, giá
 * bán, số điện thoại hay mã số thuế thật.
 */
export const MOCK_TODAY = '2026-12-26'

/** Người đang dùng trong dữ liệu mẫu: Chuyên viên Sản xuất 1 (user id 2). */
export const MOCK_ME = 'Chuyên viên Sản xuất 1'
export const MOCK_ME_ID = 2
/**
 * Quyền của người xem dữ liệu mẫu. Mặc định là Chuyên viên (plan điều 30: không có `cancel`); bài kiểm bật
 * `canCancel` để thử luồng của Quản lý sản xuất (Hủy đơn, Mở lại, Hoàn lại).
 */
/** canPrice: sửa đơn giá (`can_edit_price`); canViewPrice: xem đơn giá, công nợ (`can_view_price`). */
export const MOCK_VIEWER = { canCancel: false, canPrice: true, canViewPrice: true }

export const MOCK_PRODUCTS: MockProduct[] = [
  {
    id: 1,
    code: 'HH-A',
    name: 'Hàng hóa A',
    legal_name: 'Tên pháp lý A',
    unit_name: 'Gói',
    pack_size: 100,
    shelf_life_months: 24,
    brand_name: 'Thương hiệu X',
    category_name: 'Thành phẩm',
  },
  {
    id: 2,
    code: 'HH-B',
    name: 'Hàng hóa B',
    legal_name: 'Tên pháp lý B',
    unit_name: 'Chai',
    pack_size: 24,
    shelf_life_months: 36,
    brand_name: 'Thương hiệu X',
    category_name: 'Thành phẩm',
  },
  {
    id: 3,
    code: 'HH-C',
    name: 'Hàng hóa C',
    legal_name: 'Tên pháp lý C',
    unit_name: 'Hộp',
    pack_size: 20,
    shelf_life_months: 24,
    brand_name: 'Thương hiệu Y',
    category_name: 'Thành phẩm',
  },
  {
    id: 4,
    code: 'HH-D',
    name: 'Hàng hóa D',
    legal_name: 'Tên pháp lý D',
    unit_name: 'Túi',
    pack_size: 48,
    shelf_life_months: 36,
    brand_name: 'Thương hiệu Y',
    category_name: 'Thành phẩm',
  },
  {
    id: 5,
    code: 'HH-E',
    name: 'Hàng hóa E',
    legal_name: 'Tên pháp lý E',
    unit_name: 'Chai',
    pack_size: 10,
    shelf_life_months: 24,
    brand_name: 'Thương hiệu X',
    category_name: 'Thành phẩm',
  },
  {
    id: 6,
    code: 'HH-F',
    name: 'Hàng hóa F',
    legal_name: 'Tên pháp lý F',
    unit_name: 'Gói',
    pack_size: 60,
    shelf_life_months: 36,
    brand_name: 'Thương hiệu Y',
    category_name: 'Thành phẩm',
  },
]

export const MOCK_PROCESSORS: MockNamed[] = [
  { id: 1, name: 'Nơi gia công 1' },
  { id: 2, name: 'Nơi gia công 2' },
  { id: 3, name: 'Nơi gia công 3' },
]

export const MOCK_COMPANIES: MockNamed[] = [
  { id: 1, name: 'Công ty A' },
  { id: 2, name: 'Công ty B' },
]

/** Người dùng giả: 1 kinh doanh, 2 chuyên viên sản xuất, 3 quản lý sản xuất, 4 trưởng phòng kinh doanh, 11..17 người duyệt bảy phòng. */
export const MOCK_USERS: MockNamed[] = [
  { id: 1, name: 'Nhân viên kinh doanh 1' },
  { id: 2, name: 'Chuyên viên Sản xuất 1' },
  { id: 3, name: 'Quản lý sản xuất' },
  { id: 4, name: 'Trưởng phòng Kinh doanh' },
  { id: 11, name: 'Người duyệt Pháp lý' },
  { id: 12, name: 'Người duyệt Nguyên liệu, BTP' },
  { id: 13, name: 'Người duyệt Vật tư bao bì' },
  { id: 14, name: 'Người duyệt Giá vốn' },
  { id: 15, name: 'Người duyệt Sự cố' },
  { id: 16, name: 'Người duyệt QLDL' },
  { id: 17, name: 'Người duyệt Quản lý sản xuất' },
]

/** Bảy phòng duyệt đơn: Pháp lý duyệt trước (lượt 1), sáu phòng còn lại song song (lượt 2). */
export const MOCK_DEPTS: { key: string; name: string; stage: 1 | 2; approver_id: number }[] = [
  { key: 'pl', name: 'Pháp lý', stage: 1, approver_id: 11 },
  { key: 'nl', name: 'Nguyên liệu, BTP', stage: 2, approver_id: 12 },
  { key: 'vt', name: 'Vật tư bao bì', stage: 2, approver_id: 13 },
  { key: 'gv', name: 'Giá vốn', stage: 2, approver_id: 14 },
  { key: 'sc', name: 'Sự cố', stage: 2, approver_id: 15 },
  { key: 'dl', name: 'QLDL', stage: 2, approver_id: 16 },
  { key: 'ql', name: 'Quản lý sản xuất', stage: 2, approver_id: 17 },
]

export function mockName(list: MockNamed[], id: number | null | undefined): string {
  return list.find((row) => row.id === id)?.name ?? ''
}

export function mockProduct(id: number): MockProduct {
  const product = MOCK_PRODUCTS.find((row) => row.id === id)
  if (!product) throw new Error(`Không có sản phẩm mẫu id ${id}`)
  return product
}
