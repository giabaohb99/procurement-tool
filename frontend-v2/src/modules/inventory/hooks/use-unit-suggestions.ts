import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { unitSuggestionApi } from '../api/unit-suggestion-api'
import type { UnitApplyItem, UnitSuggestionFilters, UnitSuggestionListParams } from '../types/unit-suggestion'

/** Danh sách mã chưa có đơn vị, giữ trang cũ trong lúc chờ trang mới. */
export function useUnitSuggestions(params: UnitSuggestionListParams) {
  return useQuery({
    queryKey: queryKeys.inventory.unitSuggestions({ ...params }),
    queryFn: () => unitSuggestionApi.list(params),
    placeholderData: keepPreviousData,
  })
}

/** Popup một mã: đủ cột và 20 lần mua gần nhất. */
export function useUnitSuggestion(productId: number | null) {
  return useQuery({
    queryKey: queryKeys.inventory.unitSuggestion(productId ?? 0),
    queryFn: () => unitSuggestionApi.detail(productId ?? 0),
    enabled: Boolean(productId),
  })
}

/** Chọn nhanh theo bộ lọc (mọi trang): gọi khi bấm, không gọi lúc mở màn. */
export function useUnitQuickPick() {
  return useMutation({ mutationFn: (filters: UnitSuggestionFilters) => unitSuggestionApi.quickPick(filters) })
}

/** Đọc tệp Excel thành bảng xem trước. Không ghi gì. */
export function useUnitImport() {
  return useMutation({ mutationFn: (file: File) => unitSuggestionApi.importFile(file) })
}

/** Ghi đơn vị. Xong thì làm mới danh sách (dòng đã ghi biến khỏi bảng, dòng đếm tính lại). */
export function useUnitApply() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ items, filters }: { items: UnitApplyItem[]; filters: UnitSuggestionFilters }) =>
      unitSuggestionApi.apply(items, filters),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.inventory.unitSuggestionsAll() }),
  })
}
