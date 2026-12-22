import { ArrowLeft, MoreHorizontal, Pencil, Plus, Trash2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useIsMobile } from '@/shared/hooks/use-mobile'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { ScrollableTabsList } from '@/shared/ui/scrollable-tabs-list'
import { Skeleton } from '@/shared/ui/skeleton'
import { TAB_TRIGGER_UNDERLINE } from '@/shared/ui/tab-underline'
import { Tabs, TabsContent, TabsTrigger } from '@/shared/ui/tabs'
import { cn } from '@/shared/utils/cn'
import { LegalNameHeaderBadges } from '../components/legal-name-detail-summary'
import { PRODUCT_TAB_PRIMARY_BUTTON_CLASS } from '../components/product-tab-header-style'
import { LegalNameFormDialog } from '../components/legal-name-form-dialog'
import { LegalNameProductsTable } from '../components/legal-name-products-table'
import { LegalNameRecordsTab } from '../components/legal-name-records-tab'
import { LegalRecordFormDialog } from '../components/legal-record-form-dialog'
import { ProductHistoryTimeline } from '../components/product-history-timeline'
import { ProductTabMessage, ProductTabSection } from '../components/product-tab-section'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { useLegalName } from '../hooks/use-legal-names'

const TAB_RECORDS = 'records'
const TABS = [TAB_RECORDS, 'products', 'history']
/** Số đếm cạnh nhãn tab: chữ số nhỏ trên nền mờ, không tranh chỗ với nhãn. */
const TAB_COUNT = 'rounded-full bg-muted px-1.5 text-xs font-medium tabular-nums text-muted-foreground'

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
  const canWrite = can('legal_name', 'write')
  const canDelete = can('legal_name', 'delete')
  const isMobile = useIsMobile()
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
      {/*  Điện thoại (duoc-CR-861): ba nút gom vào ba chấm đứng cùng hàng với tên (`flex-nowrap`), nút Xóa đỏ không còn là thứ nổi nhất trang. */}
      <div className="max-md:[&>div]:mb-3 max-md:[&>div]:flex-nowrap max-md:[&>div]:gap-1 max-md:[&_h1]:text-[17px] max-md:[&_h1]:leading-snug">
      <PageHeader
        actionsClassName="max-md:w-auto max-md:shrink-0"
        leading={<Link to={appRoutes.production.legalNames} aria-label="Về danh sách tên pháp lý" className="rounded-md p-1 text-muted-foreground hover:bg-muted max-md:-mx-1.5 max-md:-mt-0.5 max-md:p-1.5"><ArrowLeft className="size-5" /></Link>}
        title={name ? name.name : 'Tên pháp lý'}
        description={name ? <LegalNameHeaderBadges name={name} /> : undefined}
        actions={name && (isMobile ? (canWrite || canDelete) && (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button type="button" variant="ghost" size="icon-sm" className="-mr-2 -mt-0.5" aria-label="Thao tác tên pháp lý"><MoreHorizontal className="size-4" /></Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              {canWrite && <DropdownMenuItem onSelect={() => setDialog('edit')}>Sửa</DropdownMenuItem>}
              {canWrite && <DropdownMenuItem onSelect={() => void toggleActive()}>{name.is_active ? 'Ngưng' : 'Dùng lại'}</DropdownMenuItem>}
              {canWrite && canDelete && <DropdownMenuSeparator />}
              {canDelete && <DropdownMenuItem variant="destructive" onSelect={() => void remove()}>Xóa</DropdownMenuItem>}
            </DropdownMenuContent>
          </DropdownMenu>
        ) : (
          <>
            {canWrite && <Button type="button" variant="outline" size="sm" onClick={() => setDialog('edit')}><Pencil className="size-4" />Sửa</Button>}
            {canWrite && <Button type="button" variant="outline" size="sm" onClick={() => void toggleActive()}>{name.is_active ? 'Ngưng' : 'Dùng lại'}</Button>}
            {canDelete && <Button type="button" variant="destructive" size="sm" onClick={() => void remove()}><Trash2 className="size-4" />Xóa</Button>}
          </>
        ))}
      />
      </div>
      {body ? <ProductTabMessage>{body}</ProductTabMessage> : isLoading || !name ? (
        <div className="space-y-4" aria-busy="true">
          <Skeleton className="h-11 w-full" />
          <Skeleton className="h-9 w-72 max-w-full" />
          <Skeleton className="h-64 w-full" />
        </div>
      ) : (
        <>
          {/*  Cùng kiểu dải tab với trang chi tiết mã (`CrudDetailPage`): dải tự cuộn ngang, khổ hẹp thành tab gạch chân. */}
          <Tabs value={tab} onValueChange={setTab} className="space-y-4 max-md:space-y-2">
            {/*  Nút *Thêm hồ sơ* đứng cùng hàng với dải tab (chỉ ở tab Hồ sơ, khi đã có hồ sơ; chưa có thì nút nằm trong khối rỗng). */}
            {/*  Điện thoại: đường kẻ chân do HÀNG này vẽ (dải tab bỏ kẻ, bỏ lề âm) nên chạy suốt dưới cả tab lẫn nút, không đứt giữa chừng. */}
            <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-2 max-md:flex-nowrap max-md:border-b">
            <ScrollableTabsList value={tab} className="min-w-0 max-md:mx-0 max-md:mb-0 max-md:[&>div]:border-b-0 max-md:[&>div]:px-0">
              <TabsTrigger value={TAB_RECORDS} className={TAB_TRIGGER_UNDERLINE}>Hồ sơ <span className={TAB_COUNT}>{name.records.length}</span></TabsTrigger>
              <TabsTrigger value="products" className={TAB_TRIGGER_UNDERLINE}>Mã đang gắn <span className={TAB_COUNT}>{name.product_count}</span></TabsTrigger>
              <TabsTrigger value="history" className={TAB_TRIGGER_UNDERLINE}>Lịch sử</TabsTrigger>
            </ScrollableTabsList>
            {tab === TAB_RECORDS && name.records.length > 0 && can('legal_name', 'create') && (
              <Button type="button" size="sm" variant={isMobile ? 'ghost' : 'default'} className={cn(PRODUCT_TAB_PRIMARY_BUTTON_CLASS, isMobile && '-mr-2 shrink-0 px-2 text-primary')} onClick={() => setDialog('record')}><Plus className="size-4" />Thêm hồ sơ</Button>
            )}
            </div>
            <TabsContent value={TAB_RECORDS}>
              <LegalNameRecordsTab records={name.records} highlightDocId={highlightDoc} onAdd={can('legal_name', 'create') ? () => setDialog('record') : undefined} />
            </TabsContent>
            <TabsContent value="products"><LegalNameProductsTable legalNameId={name.id} legalName={name.name} active={tab === 'products'} /></TabsContent>
            <TabsContent value="history"><ProductTabSection><ProductHistoryTimeline object="legal_name" id={name.id} enabled={canRead} /></ProductTabSection></TabsContent>
          </Tabs>
        </>
      )}
      {dialog === 'edit' && name && <LegalNameFormDialog name={name} onClose={() => setDialog(null)} />}
      {dialog === 'record' && name && <LegalRecordFormDialog nameId={name.id} onClose={() => setDialog(null)} />}
    </PageContainer>
  )
}
