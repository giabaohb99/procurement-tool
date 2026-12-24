import { attributeApi } from '../api/attribute-api'
import { useAttributeMutations } from './use-attributes'

/**
 * Gắn / bỏ ô của một thuộc tính ở nhiều phân loại (duoc-CR-886). Máy chủ chỉ nhận THAY CẢ BỘ ô của từng phân loại, nên mỗi phân loại đều
 * đọc bộ mới nhất ngay trước khi ghi, để không đè mất ô người khác vừa gắn. Ghi dở mà lỗi thì gọi lại vẫn đúng.
 */
export function useAssignAttributeGroups() {
  const { replaceOfGroup } = useAttributeMutations()
  return async (attributeId: number, changes: readonly { groupId: number; assigned: boolean }[]) => {
    for (const { groupId, assigned } of changes) {
      const others = (await attributeApi.listOfGroup(groupId)).map((a) => a.attribute_id).filter((id) => id !== attributeId)
      await replaceOfGroup.mutateAsync({ groupId, attributeIds: assigned ? [...others, attributeId] : others })
    }
  }
}
