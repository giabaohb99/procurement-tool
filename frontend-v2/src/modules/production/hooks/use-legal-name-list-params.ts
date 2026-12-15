import { useSearchParams } from 'react-router-dom'

import { LEGAL_CATEGORY } from '@/shared/constants/statuses'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { LegalNameListParams } from '../types/legal'

const ALL = 'all'
/** Tên tham số trên URL của tab danh sách tên (đổi bộ lọc là về trang 1). */
export const LEGAL_NAME_LIST_URL_KEYS = { category: 'category', active: 'active', page: 'page', size: 'size' }

/** Các tham số của tab danh sách tên; nơi khác (nút *Xuất Excel*) đọc cùng bộ này để xuất ĐÚNG bộ lọc và thứ tự đang xem. */
export function useLegalNameListParams(): LegalNameListParams {
  const [searchParams] = useSearchParams()
  const search = useUrlSearchParam()
  const { sortBy, sortDir } = useUrlSort()
  //  Đường dẫn gõ tay: loại lạ hoặc giá trị đang dùng lạ thì coi như chưa lọc (khỏi ăn 422 của máy chủ).
  const categoryRaw = searchParams.get(LEGAL_NAME_LIST_URL_KEYS.category) ?? ALL
  const category = LEGAL_CATEGORY.some((o) => o.value === categoryRaw) ? categoryRaw : ALL
  const activeRaw = searchParams.get(LEGAL_NAME_LIST_URL_KEYS.active) ?? ALL
  const active = activeRaw === 'true' || activeRaw === 'false' ? activeRaw : ALL
  const q = search.debouncedValue.trim()
  return {
    //  Máy chủ bỏ qua từ khóa dưới 2 ký tự; không gửi để khỏi tưởng là đang lọc.
    q: q.length >= 2 ? q : undefined,
    category: category === ALL ? undefined : Number(category),
    is_active: active === ALL ? undefined : active === 'true',
    sort_by: sortBy || undefined,
    sort_dir: sortBy ? sortDir : undefined,
  }
}

