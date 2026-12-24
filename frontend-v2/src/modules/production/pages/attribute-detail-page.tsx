import { ArrowLeft, Pencil, Power } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useSetUrlParams } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DeleteConfirmButton } from '@/shared/ui/delete-confirm-button'
import { ErrorState } from '@/shared/ui/error-state'
import { PageContainer } from '@/shared/ui/page-container'
import { ScrollableTabsList } from '@/shared/ui/scrollable-tabs-list'
import { Skeleton } from '@/shared/ui/skeleton'
import { TAB_TRIGGER_UNDERLINE } from '@/shared/ui/tab-underline'
import { Tabs, TabsContent, TabsTrigger } from '@/shared/ui/tabs'
import { AttributeDetailHero } from '../components/attribute-detail-hero'
import { AttributeGroupList } from '../components/attribute-group-list'
import { AttributeNameDialog } from '../components/attribute-name-dialog'
import { AttributeOptionList } from '../components/attribute-option-list'
import { AttributeProductTable } from '../components/attribute-product-table'
import { useAttributeDetail, useAttributeMutations } from '../hooks/use-attributes'
import { isChoiceAttribute } from '../utils/attribute-display'

const LIST = appRoutes.production.attributes

/** Trang một thuộc tính (duoc-CR-886): chia tab, mỗi tab trọn bề ngang. Bấm một lựa chọn thì sang tab *Mã đang dùng* đã lọc theo lựa chọn đó. Mọi nút sửa cần `product.approve`. */
export function AttributeDetailPage() {
  const id = Number(useParams().id)
  const navigate = useNavigate()
  const { can } = usePermission()
  const canManage = can('product', 'approve')
  const once = useSingleFlight()
  const { data: attribute, isLoading } = useAttributeDetail(id)
  const { update, remove } = useAttributeMutations()
  const [params] = useSearchParams()
  const setParams = useSetUrlParams()
  const [renaming, setRenaming] = useState(false)

  if (isLoading) return <PageContainer><Skeleton className="h-80 w-full" /></PageContainer>
  if (!attribute) {
    return (
      <ErrorState title="Không tìm thấy thuộc tính" description="Thuộc tính có thể đã bị xóa.">
        <Button variant="outline" onClick={() => navigate(LIST)}><ArrowLeft />Về danh sách</Button>
      </ErrorState>
    )
  }

  //  Lựa chọn vừa bị gộp hay xóa còn nằm trên URL thì coi như không chọn gì.
  const selectedOption = attribute.options.find((o) => String(o.id) === params.get('option'))
  const hasOptions = isChoiceAttribute(attribute)
  const allowedTabs = [...(hasOptions ? ['options'] : []), 'products', 'groups', 'history']
  const wantedTab = params.get('tab') ?? ''
  const tab = allowedTabs.includes(wantedTab) ? wantedTab : (hasOptions ? 'options' : 'products')
  const toggle = () =>
    once(async () => {
      const ok = !attribute.is_active || await confirm({
        title: 'Ngưng dùng thuộc tính',
        message: `Ô "${attribute.name}" sẽ ẩn khỏi biểu mẫu của các mã chưa nhập. Giá trị đã nhập vẫn giữ.`,
        confirmLabel: 'Ngưng dùng',
      })
      if (!ok) return
      await update.mutateAsync({ id, patch: { is_active: !attribute.is_active } }).catch(() => undefined)
    })
  const changeSection = (sectionId: number | null) =>
    void once(async () => {
      await update.mutateAsync({ id, patch: { section_id: sectionId } }).catch(() => undefined)
    })
  const removeAttribute = () =>
    once(async () => {
      try {
        await remove.mutateAsync(id)
        navigate(LIST, { replace: true })
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung.
      }
    })

  return (
    <PageContainer>
      <div className="sticky top-0 z-20 -mx-4 -mt-4 mb-4 flex flex-wrap items-center justify-between gap-3 border-b bg-canvas px-4 py-3 max-md:mb-3 max-md:py-2 lg:-mx-6 lg:-mt-6 lg:px-6">
        <Button variant="ghost" size="sm" className="-ml-2 min-w-0" asChild>
          <Link to={LIST}><ArrowLeft /><span>Danh sách<span className="max-sm:sr-only"> thuộc tính</span></span></Link>
        </Button>
        {canManage && (
          <div className="flex shrink-0 items-center gap-2 max-md:[&_button]:h-8 max-md:[&_button]:px-2.5">
            <Button type="button" variant="outline" onClick={() => setRenaming(true)}><Pencil />Đổi tên</Button>
            <Button type="button" variant="outline" disabled={update.isPending} onClick={() => void toggle()}>
              <Power />{attribute.is_active ? 'Ngưng dùng' : 'Dùng lại'}
            </Button>
            {/*  Máy chủ chỉ cho xóa thuộc tính tự tạo mà chưa mã nào dùng. */}
            {!attribute.is_system && attribute.product_count === 0 && (
              <DeleteConfirmButton recordName={attribute.name} pending={remove.isPending} onConfirm={removeAttribute} />
            )}
          </div>
        )}
      </div>
      <div className="space-y-4">
        <AttributeDetailHero attribute={attribute} onSectionChange={canManage ? changeSection : undefined} />
        <Tabs value={tab} onValueChange={(next) => setParams({ tab: next, option: null })} className="space-y-4 max-md:space-y-2">
          <ScrollableTabsList value={tab}>
            {hasOptions && <TabsTrigger value="options" className={TAB_TRIGGER_UNDERLINE}>Lựa chọn ({attribute.options.length})</TabsTrigger>}
            <TabsTrigger value="products" className={TAB_TRIGGER_UNDERLINE}>Mã đang dùng ({attribute.product_count.toLocaleString('vi-VN')})</TabsTrigger>
            <TabsTrigger value="groups" className={TAB_TRIGGER_UNDERLINE}>Phân loại ({attribute.groups.length})</TabsTrigger>
            <TabsTrigger value="history" className={TAB_TRIGGER_UNDERLINE}>Lịch sử</TabsTrigger>
          </ScrollableTabsList>
          {hasOptions && (
            <TabsContent value="options">
              <AttributeOptionList attribute={attribute} onOpenOption={(optionId) => setParams({ tab: 'products', option: String(optionId) })} />
            </TabsContent>
          )}
          <TabsContent value="products">
            <AttributeProductTable attribute={attribute} optionId={selectedOption?.id ?? null}
              onOptionChange={(next) => setParams({ option: next === null ? null : String(next) })} />
          </TabsContent>
          <TabsContent value="groups"><AttributeGroupList attribute={attribute} /></TabsContent>
          <TabsContent value="history"><AuditTimeline entity="attribute" entityId={attribute.id} /></TabsContent>
        </Tabs>
      </div>
      {renaming && (
        <AttributeNameDialog title="Đổi tên thuộc tính" description="Tên mới hiện ở mọi mã và mọi phân loại." label="Tên thuộc tính" current={attribute.name}
          onSave={(name) => update.mutateAsync({ id, patch: { name } })} onClose={() => setRenaming(false)} />
      )}
    </PageContainer>
  )
}
