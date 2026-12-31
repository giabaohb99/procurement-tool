import { Loader2, Save, Send } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUnsavedGuard } from '@/shared/hooks/use-unsaved-guard'
import { Button } from '@/shared/ui/button'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { ErrorState } from '@/shared/ui/error-state'
import { PageContainer } from '@/shared/ui/page-container'
import { MaterialCard } from '../additions/material-card'
import { SpecialItemsCard } from '../additions/special-items-card'
import { useSeedFromBom } from '../additions/use-seed-from-bom'
import { RequestDraftInfoCard, RequestDraftLinesCard } from '../components/request-draft-cards'
import { RequestLineDialog } from '../components/request-line-dialog'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { useRequestDraft } from '../hooks/use-request-draft'

/**
 * M3. Trang tạo Yêu cầu sản xuất. Sửa yêu cầu nháp, bị trả lại làm thẳng trên trang chi tiết (plan điều 60); trang này và
 * trang chi tiết dùng chung một bộ ô (`useRequestDraft`, `request-draft-cards`).
 */
export function ProductionRequestFormPage() {
  const { can } = usePermission()
  return can(PRODUCTION_ENTITY.request, 'create') ? (
    <RequestCreateForm />
  ) : (
    <ErrorState
      title="Không có quyền lập yêu cầu"
      description="Tài khoản của bạn chưa được cấp quyền tạo Yêu cầu sản xuất."
    />
  )
}

function RequestCreateForm() {
  const navigate = useNavigate()
  const draft = useRequestDraft(null)
  const [openLineIndex, setOpenLineIndex] = useState<number | null>(null)
  const [savedId, setSavedId] = useState<number | null>(null)

  useSeedFromBom(draft)
  useUnsavedGuard(draft.dirty && savedId === null)
  //  Chuyển trang SAU khi chốt chặn ở trên đã thấy là lưu xong, kẻo lưu rồi còn bị hỏi rời trang.
  useEffect(() => {
    if (savedId !== null) navigate(appRoutes.production.requestDetail(savedId), { replace: true })
  }, [savedId, navigate])

  const save = async (submit: boolean) => {
    const saved = await draft.submitSave(submit)
    if (saved) setSavedId(saved.id)
  }

  const busy = draft.saving || savedId !== null
  const openLine = openLineIndex === null ? null : (draft.values.lines[openLineIndex] ?? null)

  return (
    <PageContainer>
      {/*  Thứ tự nút như Đơn mua hàng: tiện ích bên trái, Gửi duyệt, nút lưu LUÔN đứng cuối, mép phải (L26). */}
      <DetailPageHeader
        backTo={appRoutes.production.requests}
        backLabel="Về danh sách yêu cầu"
        title="Tạo Yêu cầu sản xuất mới"
        actions={[
          {
            key: 'cancel',
            node: (
              <Button variant="outline" disabled={busy} onClick={() => navigate(appRoutes.production.requests)}>
                Hủy
              </Button>
            ),
          },
          {
            key: 'submit',
            primary: true,
            node: (
              <Button variant="outline" disabled={busy} onClick={() => void save(true)}>
                <Send className="size-4" />
                Gửi duyệt
              </Button>
            ),
          },
          {
            key: 'save',
            primary: true,
            node: (
              <Button disabled={busy} onClick={() => void save(false)}>
                {busy ? <Loader2 className="size-4 animate-spin" /> : <Save className="size-4" />}
                Tạo
              </Button>
            ),
          },
        ]}
      />

      <div ref={draft.attachForm} className="space-y-4">
        <RequestDraftInfoCard draft={draft} request={null} />
        {/*  Dòng mới chưa lưu: xóa ngay, không hỏi (L28). */}
        <RequestDraftLinesCard draft={draft} onOpenLine={setOpenLineIndex} onRemoveLine={draft.removeLine} />
        <SpecialItemsCard
          rows={draft.values.lines.filter((line) => line.product_id).length ? draft.values.lines.map((line, index) => ({ key: line.key, code: line.product_code || `Dòng ${index + 1}`, name: line.product_name, values: line, errors: draft.lineErrors[index] })) : []}
          onChange={(index, key, value) => draft.changeLine(index, { ...draft.values.lines[index], [key]: value })}
        />
        <MaterialCard
          title="Định mức và vật tư ước lượng"
          canEdit
          lines={draft.values.lines.map((line) => ({ kind: 'request', id: line.id, key: line.key, productId: line.product_id, code: line.product_code, name: line.product_name, unit: line.unit_name.toLowerCase(), qty: line.qty }))}
        />
      </div>

      <RequestLineDialog
        line={openLine}
        lineNumber={(openLineIndex ?? 0) + 1}
        requestDate={draft.requestDate}
        processors={draft.processors}
        onClose={() => setOpenLineIndex(null)}
        onApply={(line) => openLineIndex !== null && draft.changeLine(openLineIndex, line)}
      />
    </PageContainer>
  )
}
