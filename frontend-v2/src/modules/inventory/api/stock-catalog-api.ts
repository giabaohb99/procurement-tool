import { apiGet } from '@/core/api'
import type { PaginatedResult, PickerResult } from '@/shared/types/api'
import type { Warehouse } from '../types/warehouse'

/**
 * Danh mục nền của Kho sản xuất: kho (đủ cột loại kho, kho tổng, sổ kho sản xuất), công ty, thương hiệu hàng hóa, mã hàng,
 * nhà cung cấp. Không mượn hook của phân hệ khác (xem chú thích ở `inventory-catalog-api.ts`).
 */

export interface CompanyOption {
  id: number
  code?: string
  name: string
  short_name?: string
}

/** Thương hiệu hàng hóa (`/api/product-brands`) — KHÁC `/api/brands` là bộ phận đặt hàng của Thu mua. */
export interface ProductBrandOption {
  id: number
  code: string
  name: string
  is_active?: boolean
}

export interface StockProductOption {
  id: number
  code: string
  name: string
  unit: string
  stock_unit_id?: number | null
  brand_id?: number | null
  track_lot?: boolean
}

export interface SupplierOption {
  id: number
  code: string
  name: string
  is_processor?: boolean
}

export interface UnitOption {
  id: number
  code?: string
  name: string
}

export interface EmployeeOption {
  id: number
  code: string
  full_name: string
}

export interface UserOption {
  id: number
  username?: string
  full_name?: string
  code?: string
}

export const stockCatalogApi = {
  listUnits: () => apiGet<PaginatedResult<UnitOption>>('/api/units', { params: { page: 1, page_size: 500, is_active: true } }),
  /** Nhân sự yêu cầu của phiếu (`requested_by` là id NHÂN SỰ). Tìm tại máy chủ theo mã / tên. */
  searchEmployees: (search: string) =>
    apiGet<PaginatedResult<EmployeeOption>>('/api/employees', { params: { page: 1, page_size: 30, search: search || undefined } }),
  getEmployee: (id: number) => apiGet<EmployeeOption>(`/api/employees/${id}`),
  /** Tài khoản (lọc *người lập* của danh sách phiếu: `created_by` là id TÀI KHOẢN). */
  searchUsers: (search: string) =>
    apiGet<PaginatedResult<UserOption>>('/api/users', { params: { page: 1, page_size: 30, search: search || undefined } }),
  /** Mọi kho (300 là trần thực tế; danh mục hiện 20 kho). Lọc ngừng dùng, kho tổng... làm tại chỗ. */
  listWarehouses: () =>
    apiGet<PaginatedResult<Warehouse>>('/api/warehouses', { params: { page: 1, page_size: 300 } }),
  /**
   * Kho của thủ kho cho ô chọn kho ở phiếu kho (`stock_doc.read`): `null` = không lọc (phạm vi rộng hơn *của mình*), `[]` =
   * chưa được giao kho, danh sách = kho vật lý được gán cùng mọi kho con.
   */
  getMyWarehouseIds: () => apiGet<{ my_warehouse_ids: number[] | null }>('/api/warehouses/mine'),
  listCompanies: () =>
    apiGet<PaginatedResult<CompanyOption>>('/api/companies', { params: { page: 1, page_size: 200 } }),
  listProductBrands: () =>
    apiGet<PaginatedResult<ProductBrandOption>>('/api/product-brands', { params: { page: 1, page_size: 500 } }),
  /**
   * Tìm mã hàng cho dòng phiếu. Bỏ loại *phí, dịch vụ* (`item_role` 5) — không phải hàng tồn kho; gửi tham số loại mã
   * cũng tắt luôn lọc mặc định của Thu mua (chỉ loại 0, 1, 2) để thấy được bán thành phẩm, thành phẩm.
   */
  searchProducts: (search: string) =>
    apiGet<PickerResult<StockProductOption>>('/api/products', {
      //  `with_total: false` (duoc-CR-823): ô chọn không dùng tổng, bỏ câu đếm ở máy chủ.
      params: { page: 1, page_size: 30, search: search || undefined, is_active: true, item_role__ne: 5, with_total: false },
    }),
  /** Tìm nhà cung cấp / nơi gia công theo tên. Danh mục vài trăm dòng nên tìm tại máy chủ. */
  searchSuppliers: (search: string) =>
    apiGet<PaginatedResult<SupplierOption>>('/api/suppliers', {
      params: { page: 1, page_size: 30, name: search || undefined, is_active: true },
    }),
  getSupplier: (id: number) => apiGet<SupplierOption>(`/api/suppliers/${id}`),
  /** Một mã hàng theo id — để ô lọc mã của báo cáo hiện được tên mã đang chọn (đến từ đường dẫn). */
  getProduct: (id: number) => apiGet<StockProductOption>(`/api/products/${id}`),
}
