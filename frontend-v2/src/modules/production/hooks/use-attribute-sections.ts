import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { attributeSectionApi as api, type AttributeSectionInput } from '../api/attribute-section-api'

const keys = queryKeys.production

export function useAttributeSections(enabled = true) {
  return useQuery({ queryKey: keys.attributeSections, queryFn: api.list, enabled })
}

/** Ghi nhóm xong thì làm mới cả gốc thuộc tính: mỗi thuộc tính mang theo tên và thứ tự nhóm của nó. */
export function useAttributeSectionMutations() {
  const client = useQueryClient()
  const onSuccess = () => client.invalidateQueries({ queryKey: keys.allAttributes })
  return {
    /** Có `id` thì sửa nhóm đó, không thì tạo mới. */
    save: useMutation({ mutationFn: ({ id, input }: { id?: number; input: AttributeSectionInput }) => (id ? api.update(id, input) : api.create(input)), onSuccess }),
    reorder: useMutation({ mutationFn: (sectionIds: number[]) => api.reorder(sectionIds), onSuccess }),
    remove: useMutation({ mutationFn: (id: number) => api.remove(id), onSuccess }),
  }
}
