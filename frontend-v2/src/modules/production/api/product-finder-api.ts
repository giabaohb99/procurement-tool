import { apiGet } from '@/core/api'
import type { ProductFinderGroup, ProductFinderParams, ProductFinderRow } from '../types/product-finder'

/** Tra mã theo thuộc tính (duoc-CR-915, B02). */
export const productFinderApi = {
  listGroups: () => apiGet<{ items: ProductFinderGroup[] }>('/api/product-attributes/search-groups').then((d) => d.items),
  search: (params: ProductFinderParams) =>
    apiGet<{ total: number; items: ProductFinderRow[] }>('/api/product-attributes/search', { params }),
}
