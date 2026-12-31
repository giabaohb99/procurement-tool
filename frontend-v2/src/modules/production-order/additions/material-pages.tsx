import { keepPreviousData, useQueries, useQuery } from '@tanstack/react-query'
import { Boxes, FilePlus2, Layers, Scale } from 'lucide-react'
import { useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { bomApi } from '@/modules/production/api/bom-api'
import { bomWasteApi } from '@/modules/production/api/bom-waste-api'
import { BomWasteSection } from '@/modules/production/components/bom-waste-section'
import { useBom } from '@/modules/production/hooks/use-boms'
import { useBomWasteItems } from '@/modules/production/hooks/use-bom-waste'
import type { BomSummary } from '@/modules/production/types/bom'
import type { MaterialNeedResult } from '@/modules/production/types/bom-waste'
import type { Product } from '@/modules/production/types/product'
import { isBomEditable } from '@/modules/production/utils/bom-actions'
import { describePackSizes } from '@/modules/production/utils/bom-packing'
import { FINISHED_ITEM_ROLE } from '@/modules/production/utils/item-roles'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { FormCard } from '@/shared/ui/form-card'
import { NumberInput } from '@/shared/ui/number-input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/shared/ui/table'
import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import { GRID_TABLE, stripe } from './grid-table'
import { NO_BOM_RIGHT, bomName, useBomChoice } from './line-bom'
import { ExtrasEditor, QtyEquation, toPayload } from './line-extras'
import { NeedMatrix, VerdictBadge, judge, needLines } from './line-material'
import { sumQty, useSources, type Source } from './material-sources'
import type { ExtraItem } from './store'

const byBrand = (sources: Source[]) => [...new Set(sources.map((row) => row.brand))].map((brand) => ({ brand, rows: sources.filter((row) => row.brand === brand) }))

/** Danh sách thành phẩm (loại hàng HH): có mấy định mức, tồn theo thương hiệu; bấm một mã để tính vật tư. */
export function MaterialNeedListPage() {
  const canSee = usePermission().can('bom', 'read')
  const navigate = useNavigate()
  const [q, setQ] = useState('')
  const [onlyBom, setOnlyBom] = useState(true)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(20)
  const search = useDebouncedValue(q.trim(), 300)
  const products = useQuery({
    queryKey: ['production-additions', 'finished', search, page, pageSize],
    queryFn: () => apiGet<{ items: Product[]; total: number }>('/api/products', { params: { ...(search && { search }), item_role: FINISHED_ITEM_ROLE, is_active: true, page, page_size: pageSize } }),
    placeholderData: keepPreviousData,
  })
  //  Bản hiệu lực của thành phẩm; mỗi mã gom các bản của nó.
  const active = useQuery({ queryKey: ['production-additions', 'active-boms'], queryFn: () => bomApi.list({ status: [3], item_role: Number(FINISHED_ITEM_ROLE), page: 1, page_size: 200 }), enabled: canSee })
  const boms = active.data?.items ?? []
  const withBom = [...new Map(boms.map((bom) => [bom.product_id, { id: bom.product_id, code: bom.product_code, name: bom.product_name, unit: bom.base_unit_name }])).values()]
    .filter((row) => `${row.code} ${row.name}`.toLowerCase().includes(search.toLowerCase())).sort((a, b) => a.code.localeCompare(b.code))
  const rows = onlyBom ? withBom.slice((page - 1) * pageSize, page * pageSize) : (products.data?.items ?? []).map((row) => ({ id: row.id, code: row.code, name: row.name, unit: row.unit ?? '' }))
  const { allowed, sourcesOf } = useSources(rows.map((row) => row.code))
  type Row = (typeof rows)[number]
  const columns: DataTableColumn<Row>[] = [
    { key: 'code', header: 'Mã', width: 130, hideable: false, cell: (row) => <span className="font-medium text-primary">{row.code}</span> },
    { key: 'name', header: 'Tên hàng', width: 240, wrap: true, cell: (row) => row.name },
    { key: 'boms', header: 'Định mức', width: 280, wrap: true, cell: (row) => {
      const own = boms.filter((bom) => bom.product_id === row.id).sort((a, b) => Number(b.is_default) - Number(a.is_default))
      return own.length ? <ul>{own.map((bom) => <li key={bom.id}>{bomName(bom)}</li>)}</ul> : <span className="text-muted-foreground">{canSee ? 'Chưa có định mức' : NO_BOM_RIGHT}</span>
    } },
    ...(allowed ? [{ key: 'stock', header: 'Tồn theo thương hiệu', width: 240, wrap: true, cell: (row: Row) => {
      const groups = byBrand(sourcesOf(row.code))
      return groups.length ? <ul>{groups.map((group) => <li key={group.brand}>{group.brand || 'Chưa có thương hiệu'}: <b className="tabular-nums">{formatQuantity(sumQty(group.rows))}</b></li>)}</ul> : <span className="text-muted-foreground">Hết hàng</span>
    } }] : []),
    { key: 'unit', header: 'ĐVT', width: 70, cell: (row) => row.unit },
  ]
  return (
    <PageContainer>
      <PageHeader title="Tính vật tư" description="Bấm một thành phẩm để so các định mức: bản nào đủ vật tư, lấy ở kho nào, thiếu gì." />
      <Card className="p-4">
        <DataTable columns={columns} rows={rows} getRowId={(row) => row.id} idColumn={false} isLoading={active.isLoading || (!onlyBom && products.isLoading)} isError={active.isError || (!onlyBom && products.isError)} emptyMessage={canSee ? 'Không có thành phẩm nào khớp.' : `${NO_BOM_RIGHT}.`} storageKey="production.material-need-v3" onRowClick={(row) => navigate(`/production/material-need/${row.id}`)}
          toolbar={<>
            <SearchField value={q} onChange={(value) => { setQ(value); setPage(1) }} placeholder="Tìm mã, tên thành phẩm…" className="md:max-w-xs" />
            {([[true, `Có định mức (${withBom.length})`], [false, 'Tất cả thành phẩm']] as const).map(([value, label]) => <Button key={label} type="button" size="sm" className="h-9" variant={onlyBom === value ? 'default' : 'outline'} aria-pressed={onlyBom === value} onClick={() => { setOnlyBom(value); setPage(1) }}>{label}</Button>)}
          </>}
          pagination={{ page, pageSize, total: onlyBom ? withBom.length : (products.data?.total ?? 0), onPageChange: setPage, onPageSizeChange: setPageSize, unitLabel: 'mã' }} />
      </Card>
    </PageContainer>
  )
}

const ALL = 'all'
/**
 * Một thành phẩm: nhập số cần làm, so mọi định mức xem bản nào ổn nhất, rồi từng định mức một bảng vật tư với kho là cột. Dành cho
 * Kinh doanh chọn định mức trước khi lập yêu cầu.
 */
export function MaterialNeedDetailPage() {
  const productId = Number(useParams().productId) || 0
  const [params] = useSearchParams()
  const [qty, setQty] = useState(Number(params.get('qty')) || 1000)
  const [brand, setBrand] = useState(ALL)
  const settled = useDebouncedValue(qty, 400)
  const [extras, setExtras] = useState<ExtraItem[]>([])
  const payload = toPayload(useDebouncedValue(extras, 400))
  const { boms, bom, isLoading, emptyText } = useBomChoice(productId, undefined)
  const { can } = usePermission()
  const navigate = useNavigate()
  const { data: known } = useQuery({ queryKey: ['production-additions', 'brands'], queryFn: () => apiGet<{ items: { id: number; name: string }[] }>('/api/product-brands', { params: { page_size: 200 } }), staleTime: 300_000 })
  const needs = useQueries({ queries: boms.map((item) => ({ queryKey: [...queryKeys.production.materialNeed(item.id, settled), ...(payload.length ? [payload] : [])], queryFn: () => bomWasteApi.calculate(item.id, settled, payload), enabled: settled > 0, placeholderData: keepPreviousData })) })
  const plans = boms.map((item, index) => ({ bom: item, lines: needLines(needs[index].data), result: needs[index].data }))
  const stock = useSources([...new Set([...(bom ? [bom.product_code] : []), ...plans.flatMap((plan) => plan.lines.map((line) => line.component_code)).filter(Boolean)])])
  if (isLoading) return <PageContainer><Skeleton className="h-64 w-full" /></PageContainer>
  const back = { backTo: '/production/material-need', backLabel: 'Về danh sách thành phẩm' }
  if (!bom) return <PageContainer className="space-y-4"><DetailPageHeader {...back} title="Tính vật tư" /><Card className="p-4 text-sm text-muted-foreground">{can('bom', 'read') ? 'Sản phẩm này chưa có bảng định mức hiệu lực. Lập ở màn Định mức rồi quay lại.' : `${emptyText}. Nhờ quản trị thêm vai Sản xuất — Xem định mức.`}</Card></PageContainer>

  const own = brand === ALL ? '' : brand
  const unit = bom.base_unit_name.toLowerCase()
  const finished = stock.sourcesOf(bom.product_code)
  //  Cột kho chung cho mọi định mức để so ngang được; kho nhiều hàng đứng trước.
  const all = plans.flatMap((plan) => plan.lines.filter((line) => !line.other)).flatMap((line) => stock.sourcesOf(line.component_code))
  const sites = [...new Set(all.map((row) => row.site))].sort((a, b) => sumQty(all.filter((row) => row.site === b)) - sumQty(all.filter((row) => row.site === a)))
  const judged = plans.map((plan) => ({ ...plan, verdict: judge(plan.lines, settled, stock.sourcesOf, own) }))
  const ready = stock.allowed && !stock.loading && plans.every((plan) => plan.result)
  //  Ổn nhất: ít món thiếu nhất, rồi ít phải mượn nhất, rồi làm được nhiều nhất.
  const best = ready ? [...judged].sort((a, b) => a.verdict.short.length - b.verdict.short.length || a.verdict.borrow.length - b.verdict.borrow.length || b.verdict.max - a.verdict.max)[0] : undefined
  const canRequest = can(PRODUCTION_ENTITY.request, 'create')
  return (
    <PageContainer className="space-y-4">
      <DetailPageHeader {...back} title={`${bom.product_code} · ${bom.product_name}`} />
      <FormCard title="Cần sản xuất" icon={Boxes}>
        <div className="flex flex-wrap items-end gap-4">
          <div className="space-y-1.5"><p className="text-sm leading-none font-semibold">Số lượng ({unit})</p><NumberInput className="w-40 text-right" aria-label="Số lượng cần sản xuất" value={qty} onChange={setQty} /></div>
          <div className="space-y-1.5"><p className="text-sm leading-none font-semibold">Làm cho thương hiệu</p><Select value={brand} onValueChange={setBrand}><SelectTrigger className="w-56" aria-label="Làm cho thương hiệu"><SelectValue /></SelectTrigger><SelectContent><SelectItem value={ALL}>Mọi thương hiệu</SelectItem>{(known?.items ?? []).map((item) => <SelectItem key={item.id} value={item.name}>{item.name}</SelectItem>)}</SelectContent></Select></div>
          {stock.allowed && <div className="min-w-0 space-y-1.5"><p className="text-sm leading-none font-semibold">Thành phẩm đang có sẵn</p><p className="flex min-h-9 flex-wrap items-center gap-x-5 text-sm">{finished.length ? byBrand(finished).map((group) => <span key={group.brand} title={group.rows.map((row) => `${row.site}: ${formatQuantity(row.qty)}`).join('; ')}>{group.brand || 'Chưa có thương hiệu'}: <b className="tabular-nums">{formatQuantity(sumQty(group.rows))}</b> {unit}</span>) : 'Chưa kho nào có'}</p></div>}
        </div>
        <div className="mt-4 space-y-3 border-t border-dashed pt-4">
          <ExtrasEditor items={extras} onChange={setExtras} unit={unit} result={plans.find((plan) => plan.bom.id === bom.id)?.result} />
          <QtyEquation qty={settled} unit={unit} result={plans.find((plan) => plan.bom.id === bom.id)?.result} />
        </div>
      </FormCard>
      <FormCard title={`So ${boms.length} định mức`} icon={Scale}>
        <Table containerClassName={GRID_TABLE}>
          <TableHeader><TableRow className="bg-row-head hover:bg-row-head">{['Định mức', `Nếu làm ${formatQuantity(settled)} ${unit}`, 'Thiếu món nào', 'Phải mượn thương hiệu khác', own ? `Hàng của ${own} làm được` : 'Làm được tối đa', ''].map((head, index) => <TableHead key={index} className={cn(index === 4 && 'text-right')}>{head}</TableHead>)}</TableRow></TableHeader>
          <TableBody>{judged.map(({ bom: item, verdict }, index) => (
            <TableRow key={item.id} className={cn('align-top', stripe(index))}>
              <TableCell className="whitespace-normal"><a className="font-semibold text-primary hover:underline" href={`#bom-${item.id}`}>{bomName(item)}</a>{best?.bom.id === item.id && boms.length > 1 && <Badge variant="outline" className={cn('ml-2 border-transparent', TONE_CLASS.done)}>Ổn nhất</Badge>}<span className="block text-xs text-muted-foreground">{item.code}{Number(item.carton_qty) > 0 && `, ${formatQuantity(Number(item.carton_qty))} ${unit}/thùng`}</span></TableCell>
              {ready ? <>
                <TableCell><VerdictBadge verdict={verdict} /></TableCell>
                <TableCell className="whitespace-normal">{verdict.short.join(', ')}</TableCell>
                <TableCell className="whitespace-normal">{verdict.borrow.join(', ')}</TableCell>
                <TableCell className="text-right"><b className="tabular-nums">{formatQuantity(verdict.max)}</b> {unit}{verdict.limit && <span className="block text-xs text-muted-foreground">hết trước: {verdict.limit}</span>}{own && verdict.maxAll > verdict.max && <span className="block text-xs text-warning">mượn thêm thì được {formatQuantity(verdict.maxAll)}</span>}</TableCell>
              </> : <TableCell colSpan={4} className="text-muted-foreground">{stock.allowed ? 'Đang tính…' : 'Cần quyền xem Kho mới so được'}</TableCell>}
              <TableCell className="text-right">{canRequest && <Button type="button" size="sm" variant={best?.bom.id === item.id ? 'default' : 'outline'} onClick={() => navigate(`${appRoutes.production.requestNew}?product=${item.product_code}&qty=${settled}&bom=${item.id}&pack=${Number(item.carton_qty) || 0}`, { state: { extras } })}><FilePlus2 className="size-4" />Lập yêu cầu</Button>}</TableCell>
            </TableRow>
          ))}</TableBody>
        </Table>
      </FormCard>
      {judged.map(({ bom: item, lines, result, verdict }) => (
        <section key={item.id} id={`bom-${item.id}`} className="scroll-mt-4">
          <FormCard title={bomName(item)} icon={Layers} actions={ready && <VerdictBadge verdict={verdict} />}>
            {!result ? <Skeleton className="h-40 w-full" /> : <NeedMatrix lines={lines} sites={sites} stock={stock} brand={own} />}
            <Waste bom={item} result={result} />
          </FormCard>
        </section>
      ))}
      <p className="text-xs text-muted-foreground">Số trong ô kho là hàng dùng được đang có; chữ nhỏ là số máy gợi ý lấy, đúng thương hiệu trước rồi mới mượn. Phải cấp = theo định mức + hao hụt. Chỉ để tham khảo, không giữ hàng.</p>
    </PageContainer>
  )
}

/** Khoản hao hụt và làm thêm (ví dụ mẫu gửi khách) của riêng định mức, gập sẵn; khai xong thì mọi số ở trên tính lại. */
function Waste({ bom, result }: { bom: BomSummary; result: MaterialNeedResult | undefined }) {
  const { can } = usePermission()
  const { data: detail } = useBom(bom.id)
  const items = useBomWasteItems(bom.id)
  if (!detail || !items.data) return null
  return (
    <details className="mt-3 text-sm">
      <summary className="cursor-pointer font-medium text-primary">Khoản đã khai sẵn trong định mức này ({items.data.length})</summary>
      <div className="mt-2"><BomWasteSection bomId={bom.id} items={items.data} result={result} scope={{ unit: result?.unit_name || bom.base_unit_name, packs: describePackSizes(detail) }} canEdit={can('bom', 'write') && isBomEditable(detail)} /></div>
    </details>
  )
}
