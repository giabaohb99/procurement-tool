import { useMutation, useQueryClient } from '@tanstack/react-query'

import { getCrudRootKey } from '@/shared/crud'
import { queryKeys } from '@/shared/constants/query-keys'
import { legalApi } from '../api/legal-api'
import type {
  LegalDocumentCreate,
  LegalDocumentPatch,
  LegalNameInput,
  LegalNamePatch,
  LegalPartyItem,
  LegalRecordInput,
  LegalRecordPatch,
  LegalScopeItem,
} from '../types/legal'

/**
 * Mọi thao tác GHI của pháp lý (duoc-CR-824, đợt 1c). Ghi xong làm mới gốc `allLegal` (danh sách tên, chi tiết, giấy sắp hết hạn,
 * kiểm pháp lý của mã), lịch sử, danh sách mã (nhãn pháp lý, chữ tên pháp lý chép theo) và nhóm *giấy pháp lý* của màn
 * *Hạn giấy tờ nơi gia công* (cùng một đường `/expiring`). Một gốc chung nên màn nào đang mở cũng không lệch màn kia.
 */
export function useLegalMutations() {
  const queryClient = useQueryClient()
  const refresh = () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: queryKeys.production.allLegal }),
      queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory }),
      queryClient.invalidateQueries({ queryKey: queryKeys.production.legalExpiring() }),
      //  Màn *Nơi gia công được phép* đọc phạm vi hồ sơ (duoc-CR-910); lấy hai mức đầu của khóa để trúng mọi bộ lọc.
      queryClient.invalidateQueries({ queryKey: queryKeys.production.allowedProcessors().slice(0, 2) }),
      queryClient.invalidateQueries({ queryKey: getCrudRootKey('/api/products') }),
    ])
  const options = <V, R>(fn: (v: V) => Promise<R>) => ({ mutationFn: fn, onSuccess: () => void refresh() })

  return {
    createName: useMutation(options((body: LegalNameInput) => legalApi.create(body))),
    updateName: useMutation(options((v: { id: number; body: LegalNamePatch }) => legalApi.update(v.id, v.body))),
    //  Xóa tên: KHÔNG làm mới chi tiết của chính tên vừa xóa (trang còn mở sẽ gọi lại ra 404 trước khi kịp chuyển trang).
    removeName: useMutation({
      mutationFn: (id: number) => legalApi.remove(id),
      onSuccess: (_data, id) => {
        void Promise.all([
          queryClient.invalidateQueries({
            queryKey: queryKeys.production.allLegal,
            predicate: (q) => !(q.queryKey[2] === 'name' && q.queryKey[3] === id),
          }),
          queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory }),
          queryClient.invalidateQueries({ queryKey: queryKeys.production.legalExpiring() }),
          queryClient.invalidateQueries({ queryKey: getCrudRootKey('/api/products') }),
        ])
      },
    }),
    createRecord: useMutation(options((v: { nameId: number; body: LegalRecordInput }) => legalApi.createRecord(v.nameId, v.body))),
    updateRecord: useMutation(options((v: { id: number; body: LegalRecordPatch }) => legalApi.updateRecord(v.id, v.body))),
    removeRecord: useMutation(options((id: number) => legalApi.removeRecord(id))),
    setParties: useMutation(options((v: { id: number; items: LegalPartyItem[] }) => legalApi.setParties(v.id, v.items))),
    setScopes: useMutation(options((v: { id: number; items: LegalScopeItem[] }) => legalApi.setScopes(v.id, v.items))),
    createDocument: useMutation(options((v: { recordId: number; body: LegalDocumentCreate }) => legalApi.createDocument(v.recordId, v.body))),
    updateDocument: useMutation(options((v: { id: number; body: LegalDocumentPatch }) => legalApi.updateDocument(v.id, v.body))),
    removeDocument: useMutation(options((id: number) => legalApi.removeDocument(id))),
    linkProducts: useMutation(options((v: { productIds: number[]; legalNameId: number | null }) => legalApi.linkProducts(v.productIds, v.legalNameId))),
    changeLegalStatus: useMutation(
      options((v: { productId: number; legalStatus: number; note: string }) => legalApi.changeProductLegalStatus(v.productId, v.legalStatus, v.note)),
    ),
  }
}
