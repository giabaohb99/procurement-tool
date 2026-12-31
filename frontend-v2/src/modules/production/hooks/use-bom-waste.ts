import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { bomApi } from '../api/bom-api'
import { bomWasteApi } from '../api/bom-waste-api'
import type { BomWasteItem, MaterialExtraInput, MaterialNeedResult, WasteLineInput } from '../types/bom-waste'
import { isValidCalcQty } from '../utils/bom-calc-scope'

const SOURCE_LIMIT = 30
const TYPING_DELAY_MS = 400

/** Các khoản hao hụt của một bản. */
export function useBomWasteItems(bomId: number) {
  return useQuery({ queryKey: queryKeys.production.bomWasteItems(bomId), queryFn: () => bomWasteApi.items(bomId), refetchOnWindowFocus: false })
}

/** Lượng vật tư cần chuẩn bị của một bản, tự tính lại khi đổi số lượng (nơi gọi hoãn lúc đang gõ). Đang tính lại thì giữ số cũ của CHÍNH bản đó. */
export function useMaterialNeed(bomId: number, qty: number, extras: MaterialExtraInput[] = []) {
  return useQuery<MaterialNeedResult>({
    queryKey: [...queryKeys.production.materialNeed(bomId, qty), ...(extras.length ? [extras] : [])],
    queryFn: () => (extras.length ? bomWasteApi.calculate(bomId, qty, extras) : bomWasteApi.calculate(bomId, qty)),
    enabled: isValidCalcQty(qty),
    placeholderData: (previous, previousQuery) => (previousQuery?.queryKey[2] === bomId ? previous : undefined),
    refetchOnWindowFocus: false,
  })
}

/** Thêm, sửa, xóa, chép khoản của một bản, từ bản khác hay từ một bộ hao hụt. Có `scope` nên các lần ghi chạy lần lượt; ghi xong là tính lại. */
export function useBomWasteItemMutations(bomId: number) {
  const queryClient = useQueryClient()
  const itemsKey = queryKeys.production.bomWasteItems(bomId)
  const scope = { id: `bom-waste-${bomId}` }
  const setItems = (change: (items: BomWasteItem[]) => BomWasteItem[]) => queryClient.setQueryData<BomWasteItem[]>(itemsKey, (items) => items && change(items))
  const refresh = () => {
    //  Thêm hay gỡ khoản của một bộ làm đổi số định mức đang dùng bộ đó.
    void queryClient.invalidateQueries({ queryKey: queryKeys.production.wasteSets })
    void queryClient.invalidateQueries({ queryKey: queryKeys.production.allBomLists })
    void queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory })
    void queryClient.invalidateQueries({ queryKey: queryKeys.production.allMaterialNeeds })
  }
  return {
    add: useMutation({
      scope,
      mutationFn: (body: WasteLineInput & { waste_set_id?: number | null }) => bomWasteApi.addItem(bomId, body),
      onSuccess: (added) => {
        setItems((items) => [...items, added])
        refresh()
      },
    }),
    update: useMutation({
      scope,
      mutationFn: ({ id, ...body }: Partial<WasteLineInput> & { id: number }) => bomWasteApi.updateItem(bomId, id, body),
      onSuccess: (saved) => {
        setItems((items) => items.map((i) => (i.id === saved.id ? saved : i)))
        refresh()
      },
    }),
    remove: useMutation({
      scope,
      mutationFn: (id: number) => bomWasteApi.removeItem(bomId, id),
      onSuccess: (_, id) => {
        setItems((items) => items.filter((i) => i.id !== id))
        refresh()
      },
    }),
    copy: useMutation({
      scope,
      mutationFn: (sourceId: number) => bomWasteApi.copyItems(bomId, sourceId),
      onSuccess: ({ added }) => {
        setItems((items) => [...items, ...added])
        refresh()
      },
    }),
    addFromSet: useMutation({
      scope,
      mutationFn: (setId: number) => bomWasteApi.addFromSet(bomId, setId),
      onSuccess: ({ added }) => {
        setItems((items) => [...items, ...added])
        refresh()
      },
    }),
    removeMany: useMutation({
      scope,
      mutationFn: (ids: number[]) => bomWasteApi.removeItems(bomId, ids),
      onSuccess: (_, ids) => {
        setItems((items) => items.filter((i) => !ids.includes(i.id)))
        refresh()
      },
    }),
  }
}

/** Tìm định mức để chép khoản hao hụt; trống từ khóa thì vẫn ra 30 bản mới nhất. */
export function useBomWasteSources(keyword: string) {
  const params = { q: useDebouncedValue(keyword.trim(), TYPING_DELAY_MS) || undefined, page_size: SOURCE_LIMIT }
  return useQuery({ queryKey: queryKeys.production.boms(params), queryFn: () => bomApi.list(params), staleTime: 60_000 })
}
