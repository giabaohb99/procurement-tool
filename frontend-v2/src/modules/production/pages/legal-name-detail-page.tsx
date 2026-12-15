import { ArrowLeft, Pencil, Plus, Trash2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { ScrollableTabsList } from '@/shared/ui/scrollable-tabs-list'
import { Skeleton } from '@/shared/ui/skeleton'
import { TAB_TRIGGER_UNDERLINE } from '@/shared/ui/tab-underline'
import { Tabs, TabsContent, TabsTrigger } from '@/shared/ui/tabs'
import { LegalNameFormDialog } from '../components/legal-name-form-dialog'
import { LegalNameProductsTable } from '../components/legal-name-products-table'
import { LegalRecordCard } from '../components/legal-record-card'
import { LegalRecordFormDialog } from '../components/legal-record-form-dialog'
import { ProductHistoryTimeline } from '../components/product-history-timeline'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { useLegalName } from '../hooks/use-legal-names'

const TAB_RECORDS = 'records'
const TABS = [TAB_RECORDS, 'products', 'history']

/** Trang một tên pháp lý. `key` theo `:id`: đổi tên (Quay lại / Tiến của trình duyệt) thì dựng trang mới, hộp đang mở và tab không dính sang tên khác. */
export function LegalNameDetailPage() {
  const { id } = useParams()
  return <LegalNameDetailContent key={id ?? ''} />
}

function LegalNameDetailContent() {
  const { id } = useParams()
  const nameId = Number(id)
  const validId = Number.isInteger(nameId) && nameId > 0
  const navigate = useNavigate()
  const location = useLocation()
  const [searchParams] = useSearchParams()
  const { can } = usePermission()
  const canRead = can('legal_name', 'read')
  const { updateName, removeName } = useLegalMutations()
  const { data: name, isLoading, isError } = useLegalName(validId ? nameId : null, canRead)
  const [tabParam, setTab] = useUrlParamState('tab', TAB_RECORDS)
  //  `?tab=` lạ rơi về tab đầu, không để trang trắng.
  const tab = TABS.includes(tabParam) ? tabParam : TAB_RECORDS
  const [dialog, setDialog] = useState<'edit' | 'record' | null>(null)
  const scrolled = useRef(false)
  const highlightDoc = Number(searchParams.get('doc')) || null

  //  Từ màn *Giấy sắp hết hạn* tới đây với `#record-<id>`: cuộn tới hồ sơ một lần khi đã có dữ liệu.
  useEffect(() => {
    if (!name || scrolled.current || !location.hash.startsWith('#record-')) return
    scrolled.current = true
    document.getElementById(location.hash.slice(1))?.scrollIntoView({ block: 'start' })
  }, [name, location.hash])

  const toggleActive = async () => {
    if (!name) return
    const stopping = name.is_active
    const ok = await confirm({
      title: stopping ? 'Ngưng tên pháp lý?' : 'Dùng lại tên pháp lý?',
      message: stopping ? `Tên "${name.name}" ngưng thì không còn xuất hiện trong ô chọn tên mới; mã đang gắn vẫn giữ.` : `Tên "${name.name}" sẽ hiện lại trong ô chọn tên.`,
      confirmLabel: stopping ? 'Ngưng' : 'Dùng lại',
      tone: stopping ? 'danger' : 'default',
    })
    if (!ok) return
    try {
      await updateName.mutateAsync({ id: name.id, body: { is_active: !stopping } })
      toast.success(stopping ? 'Đã ngưng tên pháp lý' : 'Đã dùng lại tên pháp lý')
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }
  const remove = async () => {
    if (!name) return
    const docs = name.records.reduce((sum, r) => sum + r.documents.length, 0)
    const ok = await confirm({
      title: 'Xóa tên pháp lý?',
      message: `Xóa tên "${name.name}" kéo theo ${name.records.length} hồ sơ và ${docs} giấy tờ (kèm bản quét). Không hoàn tác được. Tên còn mã đang gắn thì máy chủ không cho xóa, khi đó chỉ ngưng dùng được.`,
      confirmLabel: 'Xóa tên',
    })
    if (!ok) return
    try {
      await removeName.mutateAsync(name.id)
      toast.success('Đã xóa tên pháp lý')
      void navigate(appRoutes.production.legalNames)
    } catch (error) {
      toast.error(extractErrorMessage(error))
    }
  }

  const body = !validId ? 'Đường dẫn tên pháp lý không hợp lệ.' : !canRead ? 'Bạn chưa được cấp quyền xem tên pháp lý.' : isError ? 'Không tải được tên pháp lý. Tên có thể đã bị xóa.' : null
  return (
    <PageContainer>
      <PageHeader
        leading={<Link to={appRoutes.production.legalNames} aria-label="Về danh sách tên pháp lý" className="rounded-md p-1 text-muted-foreground hover:bg-muted"><ArrowLeft className="size-5" /></Link>}
        title={name ? name.name : 'Tên pháp lý'}
        description={name ? <span>{name.code} · {name.category_label}{name.is_active ? '' : ' · Ngưng dùng'}</span> : undefined}
        actions={name && (
          <>
            {can('legal_name', 'write') && <Button type="button" variant="outline" size="sm" onClick={() => setDialog('edit')}><Pencil className="size-4" />Sửa</Button>}
            {can('legal_name', 'write') && <Button type="button" variant="outline" size="sm" onClick={() => void toggleActive()}>{name.is_active ? 'Ngưng' : 'Dùng lại'}</Button>}
            {can('legal_name', 'delete') && <Button type="button" variant="destructive" size="sm" onClick={() => void remove()}><Trash2 className="size-4" />Xóa</Button>}
          </>
        )}
      />
      {body ? <p className="py-6 text-center text-sm text-muted-foreground">{body}</p> : isLoading || !name ? <Skeleton className="h-40 w-full" /> : (
        <>
          <Card className="grid gap-3 p-4 sm:grid-cols-2">
            <div><div className="text-xs text-muted-foreground">Hoạt chất</div><div className="break-words text-sm">{name.active_ingredient || <span className="text-muted-foreground">Chưa ghi</span>}</div></div>
            <div><div className="text-xs text-muted-foreground">Ghi chú</div><div className="break-words text-sm">{name.note || <span className="text-muted-foreground">Chưa ghi</span>}</div></div>
          </Card>
          <Tabs value={tab} onValueChange={setTab}>
            <ScrollableTabsList value={tab} className="mb-2 max-md:mb-0">
              <TabsTrigger value={TAB_RECORDS} className={TAB_TRIGGER_UNDERLINE}>Hồ sơ <Badge variant="secondary" className="ml-1">{name.records.length}</Badge></TabsTrigger>
              <TabsTrigger value="products" className={TAB_TRIGGER_UNDERLINE}>Mã đang gắn <Badge variant="secondary" className="ml-1">{name.product_count}</Badge></TabsTrigger>
              <TabsTrigger value="history" className={TAB_TRIGGER_UNDERLINE}>Lịch sử</TabsTrigger>
            </ScrollableTabsList>
            <TabsContent value={TAB_RECORDS} className="space-y-4">
              {can('legal_name', 'create') && <div className="flex justify-end"><Button type="button" size="sm" onClick={() => setDialog('record')}><Plus className="size-4" />Thêm hồ sơ</Button></div>}
              {name.records.length === 0 && <p className="py-6 text-center text-sm text-muted-foreground">Tên này chưa có hồ sơ nào.</p>}
              {name.records.map((r) => <LegalRecordCard key={r.id} record={r} highlightDocId={highlightDoc} />)}
            </TabsContent>
            <TabsContent value="products"><LegalNameProductsTable legalNameId={name.id} legalName={name.name} active={tab === 'products'} /></TabsContent>
            <TabsContent value="history"><ProductHistoryTimeline object="legal_name" id={name.id} enabled={canRead} /></TabsContent>
          </Tabs>
        </>
      )}
      {dialog === 'edit' && name && <LegalNameFormDialog name={name} onClose={() => setDialog(null)} />}
      {dialog === 'record' && name && <LegalRecordFormDialog nameId={name.id} onClose={() => setDialog(null)} />}
    </PageContainer>
  )
}
