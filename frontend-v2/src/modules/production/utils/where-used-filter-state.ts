/** Giá trị ô chọn nơi sản xuất của tab *Dùng trong sản phẩm*: `all` là mọi nơi, `0` là làm trong nhà (nơi làm dùng chung), số khác là mã nơi gia công. */
export const WHERE_USED_ALL = 'all'
export const WHERE_USED_IN_HOUSE = '0'

export interface WhereUsedFilterState {
  onlyActive: boolean
  defaultOnly: boolean
  processor: string
}

/** Mặc định: chỉ bản đang hiệu lực (như máy chủ), không giới hạn bản mặc định, mọi nơi sản xuất. */
export const INITIAL_WHERE_USED_FILTERS: WhereUsedFilterState = { onlyActive: true, defaultOnly: false, processor: WHERE_USED_ALL }
