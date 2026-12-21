import { apiGet } from '@/core/api'

/** Kết quả `GET /api/products/code-check` (bao-CR-810): mã sau chuẩn hóa và mã đã có nếu trùng. */
export interface ProductCodeCheck {
  code: string
  exists: boolean
  product_id: number | null
  product_code: string
  product_name: string
}

/** Kết quả `GET /api/products/code-suggestion`: `code` null khi máy không suy ra được tiền tố. */
export interface ProductCodeSuggestion {
  code: string | null
  prefix: string | null
  basis: 'item_group' | 'item_role' | null
}

/** Kiểm một mã sắp tạo đã có chưa (không phân biệt hoa thường, không lọc loại mã). Cần `product.create`. */
export function checkProductCode(code: string): Promise<ProductCodeCheck> {
  return apiGet<ProductCodeCheck>('/api/products/code-check', { params: { code } })
}

/** Gợi ý mã kế tiếp theo phân loại (tên) hoặc loại mã 1 đến 5. Cần `product.create`. */
export function suggestProductCode(params: { itemGroup: string; itemRole: string }): Promise<ProductCodeSuggestion> {
  return apiGet<ProductCodeSuggestion>('/api/products/code-suggestion', {
    params: {
      ...(params.itemGroup ? { item_group: params.itemGroup } : {}),
      ...(params.itemRole ? { item_role: params.itemRole } : {}),
    },
  })
}
