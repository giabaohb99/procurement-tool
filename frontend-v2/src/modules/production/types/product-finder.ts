import type { ProductAttributeValue } from './attribute'

/** Một điều kiện thuộc tính, đúng dạng máy chủ nhận (duoc-CR-915). Mọi điều kiện phải cùng đúng. */
export type FinderCondition =
  | { attribute_id: number; kind: 'option_in'; option_ids: number[] }
  | { attribute_id: number; kind: 'num_between'; min?: number; max?: number; unit_id?: number }
  | { attribute_id: number; kind: 'bool'; state: 'yes' | 'no' | 'unset' }

export type ProductFinderParams = {
  /** Bỏ trống là tìm trên mọi phân loại, khi đó phải có `q`. */
  item_group_id?: number
  /** Chuỗi JSON của `FinderCondition[]`. */
  conditions?: string
  /** `-1` là mã dùng chung (không gắn thương hiệu). */
  brand_id?: number
  biz_status?: number
  q?: string
  sort_by?: string
  sort_dir?: 'asc' | 'desc'
  page: number
  page_size: number
}

export type ProductFinderRow = {
  id: number
  code: string
  name: string
  brand_id: number | null
  brand_name: string
  item_group: string
  biz_status: number
  biz_status_label: string
  design_status: number
  design_status_label: string
  is_active: boolean
  thumbnail_url: string
  thumbnail_link_id: number | null
  /** Theo id thuộc tính; mã chưa ghi thuộc tính nào thì không có khóa đó. */
  values: Record<string, ProductAttributeValue | null>
}

/** Một phân loại ở bước đầu của màn tra. `filled_count` là số mã đã khai ít nhất một thuộc tính của phân loại. */
export type ProductFinderGroup = {
  id: number
  name: string
  product_count: number
  filled_count: number
  attribute_names: string[]
}
