import { Plus } from 'lucide-react'
import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { PageContainer } from '@/shared/ui/page-container'
import { ScrollableTabsList } from '@/shared/ui/scrollable-tabs-list'
import { SearchField } from '@/shared/ui/search-field'
import { TAB_LIST_UNDERLINE_ALWAYS, TAB_TRIGGER_UNDERLINE_ALWAYS } from '@/shared/ui/tab-underline'
import { Tabs, TabsContent, TabsTrigger } from '@/shared/ui/tabs'
import { cn } from '@/shared/utils/cn'
import { matchesVietnamese } from '@/shared/utils/vn-text'
import { WasteLineTable } from '../components/waste-line-table'
import { WasteSetBomTable } from '../components/waste-set-bom-table'
import { WasteSetMenu } from '../components/waste-set-menu'
import { WasteSetStar } from '../components/waste-set-star'
import { useBomList } from '../hooks/use-bom-list'
import { useWasteLineDraft } from '../hooks/use-waste-line-draft'
import { useWasteSet, useWasteSetItemMutations } from '../hooks/use-waste-sets'
import type { WasteSetDetail } from '../types/bom-waste'
import { toastOnError } from '../utils/toast-on-error'
import { CATALOG_UNIT } from '../utils/waste-basis'
import { buildWasteSetBomParams } from '../utils/waste-set-bom-params'

const TAB_ITEMS = 'items'
const TAB_BOMS = 'boms'

function WasteSetItems({ set, canWrite }: { set: WasteSetDetail; canWrite: boolean }) {
  const { add, update, remove } = useWasteSetItemMutations(set.id)
  const [keyword, setKeyword] = useState('')
  const draftState = useWasteLineDraft((input) => toastOnError(() => add.mutateAsync(input)))
  const wanted = keyword.trim()
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <SearchField value={keyword} onChange={setKeyword} placeholder="Tìm khoản" className="min-w-0 flex-1 md:max-w-xs" />
        {canWrite && (
          //  Giữ con trỏ ở dòng đang gõ: không thì bấm nút là dòng tự lưu rồi đóng trước khi cú bấm tới nơi.
          <Button
            type="button"
            className="h-9 px-3"
            onMouseDown={(e) => draftState.draft && e.preventDefault()}
            onClick={() => {
              //  Khoản mới có thể không khớp chữ đang tìm: bỏ lọc để thấy nó sau khi thêm.
              setKeyword('')
              draftState.start()
            }}
          >
            <Plus className="size-4" aria-hidden /> Thêm khoản
          </Button>
        )}
      </div>
      <WasteLineTable
        lines={set.items}
        isVisible={(line) => matchesVietnamese(line.name, wanted)}
        draftState={draftState}
        scope={{ unit: CATALOG_UNIT }}
        canEdit={canWrite}
        emptyText={wanted ? 'Không có khoản nào khớp ô tìm.' : 'Bộ này chưa có khoản nào.'}
        storageKey="production.waste-set-items"
        nameWidth={460}
        onAdd={add.mutateAsync}
        onUpdate={(id, change) => update.mutateAsync({ id, ...change })}
        onRemove={remove.mutateAsync}
        onRestore={({ name, qty, basis, line_no }) => add.mutateAsync({ name, qty: Number(qty), basis, line_no })}
      />
    </div>
  )
}

/** Trang một bộ hao hụt (duoc-CR-924): tên, dấu sao, rồi hai tab: các khoản sửa ngay trong bảng, và các định mức đang dùng bộ. */
export function WasteSetDetailPage() {
  const id = Number(useParams().id)
  const navigate = useNavigate()
  const { can } = usePermission()
  const canRead = can('bom', 'read')
  const canWrite = can('bom', 'write')
  const { data: set, isError, error } = useWasteSet(id, canRead)
  const bomCount = useBomList(buildWasteSetBomParams(id), canRead && id > 0)
  const [tabParam, setTab] = useUrlParamState('tab', TAB_ITEMS)
  const tab = tabParam === TAB_BOMS ? TAB_BOMS : TAB_ITEMS
  const listUrl = appRoutes.production.wasteSets

  const problem = !canRead ? 'Bạn chưa được cấp quyền xem bộ hao hụt.' : isError ? extractErrorMessage(error) : !(id > 0) ? 'Không tìm thấy bộ hao hụt.' : ''
  if (problem || !set) {
    return (
      <PageContainer>
        <DetailPageHeader backTo={listUrl} backLabel="Về danh sách bộ hao hụt" title="Bộ hao hụt" />
        <p className="py-8 text-center text-sm text-muted-foreground">{problem || 'Đang tải…'}</p>
      </PageContainer>
    )
  }
  return (
    <PageContainer>
      <DetailPageHeader
        className="mb-0"
        backTo={listUrl}
        backLabel="Về danh sách bộ hao hụt"
        title={set.name}
        badges={<WasteSetStar set={set} canWrite={canWrite} />}
        primaryActions={
          canWrite && (
            <WasteSetMenu
              set={set}
              className="size-9 border"
              onDuplicated={(copyId) => void navigate(appRoutes.production.wasteSetDetail(copyId))}
              onRemoved={() => void navigate(listUrl, { replace: true })}
            />
          )
        }
      />
      <div className="mt-1 mb-4 space-y-0.5 text-sm text-muted-foreground">
        {set.note && <p className="text-foreground [overflow-wrap:anywhere]">{set.note}</p>}
        <p>Sửa ở đây không đổi các định mức đã dùng bộ này.</p>
      </div>
      <Card className="gap-0 overflow-hidden p-0">
        <Tabs value={tab} onValueChange={setTab} className="gap-0">
          <ScrollableTabsList value={tab} scroll="always" className="max-md:mx-0" listClassName={cn(TAB_LIST_UNDERLINE_ALWAYS, 'gap-5 border-b-0 px-0 max-md:h-auto')}>
            <TabsTrigger value={TAB_ITEMS} className={TAB_TRIGGER_UNDERLINE_ALWAYS}>Khoản hao hụt</TabsTrigger>
            <TabsTrigger value={TAB_BOMS} className={TAB_TRIGGER_UNDERLINE_ALWAYS}>Định mức đang dùng ({bomCount.data?.total ?? '…'})</TabsTrigger>
          </ScrollableTabsList>
          <TabsContent value={TAB_ITEMS} className="p-4 max-md:p-3"><WasteSetItems key={set.id} set={set} canWrite={canWrite} /></TabsContent>
          <TabsContent value={TAB_BOMS} className="p-4 max-md:p-3"><WasteSetBomTable key={set.id} setId={set.id} /></TabsContent>
        </Tabs>
      </Card>
    </PageContainer>
  )
}
