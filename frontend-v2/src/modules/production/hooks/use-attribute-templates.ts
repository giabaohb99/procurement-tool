import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { attributeTemplateApi as api, type AttributeTemplateInput } from '../api/attribute-template-api'

const KEY = queryKeys.production.attributeTemplates

export function useAttributeTemplates(enabled = true) {
  return useQuery({ queryKey: KEY, queryFn: api.list, enabled })
}

export function useAttributeTemplateMutations() {
  const client = useQueryClient()
  const onSuccess = () => client.invalidateQueries({ queryKey: KEY })
  return {
    /** Có `id` thì thay mẫu đó, không thì tạo mới. */
    save: useMutation({
      mutationFn: ({ id, input }: { id?: number; input: AttributeTemplateInput }) => (id ? api.replace(id, input) : api.create(input)),
      onSuccess,
    }),
    remove: useMutation({ mutationFn: (id: number) => api.remove(id), onSuccess }),
  }
}
