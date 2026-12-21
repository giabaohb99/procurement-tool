import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { stockApi } from '../api/stock-api'
import { stockCatalogApi } from '../api/stock-catalog-api'
import type { StockReasonPatch } from '../types/stock-doc'

/** Danh mục nền đổi rất thưa — giữ 5 phút. */
const CATALOG_STALE_TIME = 5 * 60 * 1000

/**
 * Mỗi hook nhận `enabled` để nơi gọi TẮT khi thiếu quyền đọc danh mục đó (`company.read`, `supplier.read`,
 * `product.read`): hook chạy trước mọi nhánh trả sớm của trang, để nó gọi là người dùng ăn toast 403 vô cớ.
 */
type Enabled = { enabled?: boolean }

export function useStockWarehouses({ enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockWarehouses(),
    queryFn: stockCatalogApi.listWarehouses,
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}

/**
 * Id kho của thủ kho (`/api/warehouses/mine`); `null` = không lọc. Gán thủ kho đổi thưa nên giữ như danh mục; nằm dưới khóa
 * `stock-warehouses` nên làm mới danh mục kho cũng làm mới nó.
 */
export function useMyWarehouseIds({ enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockMyWarehouseIds(),
    //  Máy chủ cũ chưa có khóa thì coi như không lọc (TanStack Query không nhận `undefined`).
    queryFn: async () => (await stockCatalogApi.getMyWarehouseIds())?.my_warehouse_ids ?? null,
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}

export function useStockCompanies({ enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockCompanies(),
    queryFn: stockCatalogApi.listCompanies,
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}

export function useProductBrands({ enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.productBrands(),
    queryFn: stockCatalogApi.listProductBrands,
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}

export function useStockReasons(docType?: number, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockReasons(docType),
    queryFn: () => stockApi.listReasons(docType),
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}

/**
 * Sửa một loại nhập xuất (`warehouse.write`): ngăn đi / ngăn đến, tên, mô tả, ngừng dùng / dùng lại; chỉ gửi ô đổi. Lưu xong dọn
 * mọi khóa `stock-reasons` để ô chọn ở phiếu kho lấy bản mới (loại ngừng dùng tự ẩn).
 */
export function useUpdateReason() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, ...payload }: StockReasonPatch & { id: number }) => stockApi.updateReason(id, payload),
    //  Trả promise: mutateAsync chờ danh sách tải lại, nút Ngừng dùng / Dùng lại đổi chữ rồi mới bấm tiếp được.
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.inventory.stockReasonsAll() }),
  })
}

/** Tìm mã hàng theo từ khóa đã hoãn. */
export function useStockProductSearch(search: string, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockProducts(search),
    queryFn: () => stockCatalogApi.searchProducts(search),
    placeholderData: keepPreviousData,
    staleTime: 60 * 1000,
    enabled,
  })
}

/** Một mã hàng theo id — nhãn của giá trị đang lọc khi nó không nằm trong 30 dòng tìm được. */
export function useStockProductById(id: number | null, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockProduct(id ?? 0),
    queryFn: () => stockCatalogApi.getProduct(id ?? 0),
    staleTime: CATALOG_STALE_TIME,
    enabled: enabled && !!id,
  })
}

export function useSupplierSearch(search: string, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockSuppliers(search),
    queryFn: () => stockCatalogApi.searchSuppliers(search),
    placeholderData: keepPreviousData,
    staleTime: 60 * 1000,
    enabled,
  })
}

/** Một nhà cung cấp theo id — để ô chọn hiện được TÊN của giá trị đang lưu khi nó không nằm trong 30 dòng tìm được. */
export function useSupplierById(id: number | null, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockSupplier(id ?? 0),
    queryFn: () => stockCatalogApi.getSupplier(id ?? 0),
    staleTime: CATALOG_STALE_TIME,
    enabled: enabled && !!id,
  })
}

export function useStockUnits({ enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockUnits(),
    queryFn: stockCatalogApi.listUnits,
    staleTime: CATALOG_STALE_TIME,
    enabled,
  })
}

export function useEmployeeSearch(search: string, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockEmployees(search),
    queryFn: () => stockCatalogApi.searchEmployees(search),
    placeholderData: keepPreviousData,
    staleTime: 60 * 1000,
    enabled,
  })
}

export function useEmployeeById(id: number | null, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockEmployee(id ?? 0),
    queryFn: () => stockCatalogApi.getEmployee(id ?? 0),
    staleTime: CATALOG_STALE_TIME,
    enabled: enabled && !!id,
  })
}

export function useUserSearch(search: string, { enabled = true }: Enabled = {}) {
  return useQuery({
    queryKey: queryKeys.inventory.stockUsers(search),
    queryFn: () => stockCatalogApi.searchUsers(search),
    placeholderData: keepPreviousData,
    staleTime: 60 * 1000,
    enabled,
  })
}
