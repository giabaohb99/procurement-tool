import { Download, FileUp, ListChecks, Loader2, Save, TriangleAlert } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { HelpArticleButton } from '@/modules/inventory/components/help-article-button'
import { DataTable } from '@/shared/data-table'
import { createSelectionColumn } from '@/shared/data-table/selection-column'
import type { DataTableColumn } from '@/shared/data-table/types'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useClearUrlParams, useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Checkbox } from '@/shared/ui/checkbox'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Label } from '@/shared/ui/label'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { unitSuggestionApi } from '../api/unit-suggestion-api'
import { UnitImportDialog } from '../components/unit-import-dialog'
import { UnitPickCell, type UnitChoice } from '../components/unit-pick-cell'
import { UnitSuggestionDialog } from '../components/unit-suggestion-dialog'
import { useItemGroupOptions } from '../hooks/use-inventory-catalog'
import { useStockUnits } from '../hooks/use-stock-catalog'
import { useUnitApply, useUnitQuickPick, useUnitSuggestions } from '../hooks/use-unit-suggestions'
import {
  UNIT_APPLY_LIMIT,
  type UnitApplyItem,
  type UnitApplyResult,
  type UnitSuggestionFilters,
  type UnitSuggestionKindFilter,
  type UnitSuggestionRow,
  type UnitSuggestionSummary,
} from '../types/unit-suggestion'
import {
  addQuickPick,
  collectApply,
  EMPTY_PICK,
  fillSelected,
  pickManual,
  shownUnit,
  toggleRow,
  toggleRows,
  type UnitPickState,
} from '../utils/unit-pick-state'
import { preferredUnits, suggestionText } from '../utils/unit-suggestion-display'

const ALL = 'all'
const FILTER_KEYS = ['item_group', 'kind', 'unit_id', 'inactive']
const DEFAULT_PAGE_SIZE = 50

const KIND_OPTIONS: { value: UnitSuggestionKindFilter; label: string }[] = [
  { value: 'one', label: 'Một đơn vị' },
  { value: 'many', label: 'Nhiều đơn vị' },
  { value: 'packaging', label: 'Có cảnh báo đóng gói' },
  { value: 'none', label: 'Chưa mua lần nào' },
]

const nf = (value: number) => value.toLocaleString('vi-VN')
const idOf = (value: string) => (/^[1-9]\d{0,17}$/.test(value) ? Number(value) : undefined)

/** Dòng đếm đầu màn (plan 261224 mục 3.4). */
function summaryText(summary: UnitSuggestionSummary): string {
  if (summary.missing === 0) return 'Không còn mã nào chưa có đơn vị theo bộ lọc này.'
  return (
    `Còn ${nf(summary.missing)} mã chưa có đơn vị: ${nf(summary.one)} có gợi ý một đơn vị, ` +
    `${nf(summary.many)} nhiều đơn vị, ${nf(summary.none)} chưa mua lần nào.`
  )
}

/**
 * Màn *Mã chưa có đơn vị* (bao-CR-810, plan `doc/erp/kho/plans/261224-goi-y-don-vi-theo-dmh/plan.md` mục 3). Kho không lập
 * phiếu được cho mã chưa có đơn vị tồn; màn đọc các lần đã mua mã đó (dòng ĐMH, lịch sử mua cũ, sổ Misa) và gợi ý một đơn vị
 * kèm lý do. Người dùng xem, sửa, tick rồi bấm **Ghi đơn vị**. Máy KHÔNG tự ghi.
 *
 * - Xem: cần `product.write` HOẶC `stock.read` (gác ở menu, máy chủ gác lại). Số ĐMH cần `purchase_order.read`, tên NCC
 *   cần `supplier.read`: thiếu quyền thì máy chủ trả null, popup hiện gạch.
 * - Tick, chọn đơn vị, Ghi: `product.write`. Nhập Excel: `product.import`.
 * - Dòng nhiều đơn vị, dòng có cảnh báo đóng gói không chọn sẵn: người dùng phải tự chọn (luật plan mục 3.3, 5).
 */
export function UnitSuggestionPage() {
  const { can } = usePermission()
  const canWrite = can('product', 'write')
  const canImport = canWrite && can('product', 'import')

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [itemGroup, setItemGroup] = useUrlParamState('item_group', ALL)
  const [kind, setKind] = useUrlParamState('kind', ALL)
  const [unitFilter, setUnitFilter] = useUrlParamState('unit_id', '')
  const [inactive, setInactive] = useUrlParamState('inactive', '')
  const clearUrlParams = useClearUrlParams()
  const [pageSize, setPageSize] = useState(DEFAULT_PAGE_SIZE)

  const filters = useMemo<UnitSuggestionFilters>(
    () => ({
      q: debouncedValue.trim() || undefined,
      item_group: itemGroup === ALL ? undefined : itemGroup,
      kind: KIND_OPTIONS.some((option) => option.value === kind) ? (kind as UnitSuggestionKindFilter) : undefined,
      unit_id: idOf(unitFilter),
      include_inactive: inactive === '1' || undefined,
    }),
    [debouncedValue, itemGroup, kind, unitFilter, inactive],
  )
  const [page, setPage] = usePageResetOnFilterChange([filters, pageSize])
  const { data, isLoading, isError, error, isPlaceholderData } = useUnitSuggestions({ ...filters, page, page_size: pageSize })
  const rows = useMemo(() => data?.items ?? [], [data])

  //  Rà U1: danh mục `/api/item-groups` thiếu các tên đang có trong bảng (Bao, Can, Chai...). Máy chủ trả `item_groups` theo
  //  đúng các mã chưa có đơn vị; chưa có thì mới dùng danh mục. Giữ danh sách lần trước để ô lọc không nhảy khi tải lại.
  const canReadGroups = can('item_group', 'read')
  const { data: groupCatalog } = useItemGroupOptions({ enabled: canReadGroups && data != null && !data.item_groups })
  const lastGroups = useRef<string[]>([])
  const groupNames = useMemo(() => {
    const names = data?.item_groups ?? groupCatalog?.items.map((group) => group.name)
    if (names) lastGroups.current = names
    return lastGroups.current
  }, [data?.item_groups, groupCatalog])
  const showGroupFilter = canReadGroups || Boolean(data?.item_groups)
  const canReadUnits = can('unit', 'read')
  const { data: unitCatalog } = useStockUnits({ enabled: canReadUnits })
  const units = useMemo<UnitChoice[]>(
    () => (unitCatalog?.items ?? []).map((unit) => ({ id: unit.id, name: unit.name })),
    [unitCatalog],
  )

  const [pick, setPick] = useState<UnitPickState>(EMPTY_PICK)
  const [fillUnit, setFillUnit] = useState('')
  const [opened, setOpened] = useState<UnitSuggestionRow | null>(null)
  const [importing, setImporting] = useState(false)
  const [result, setResult] = useState<UnitApplyResult | null>(null)
  //  Chọn nhanh bị cắt ở 500 mã: nhớ tổng số khớp bộ lọc để hộp xác nhận nói rõ *500 trong 2.691 mã* (plan mục 3.5, rà M2).
  //  `warned`: mã một đơn vị có cảnh báo đóng gói, dòng đếm có tính nhưng Chọn nhanh bỏ qua (kiểm dev A5: lọc Can đếm 6, chọn 5).
  //  Gắn với bộ lọc lúc chọn nhanh: đổi bộ lọc thì số cũ không còn đúng, hộp xác nhận không nói nữa (n1 rà gộp 25/12).
  const [quickState, setQuickInfo] = useState<{ total: number; warned: number; filterKey: string } | null>(null)
  const quickPick = useUnitQuickPick()
  const apply = useUnitApply()
  //  `disabled={isPending}` không chặn bấm đúp (bẫy biểu mẫu duoc-CR-317): giữ cờ bằng ref.
  const busy = useRef(false)

  const filtering = Boolean(filters.q || filters.item_group || filters.kind || filters.unit_id || filters.include_inactive)
  const filterKey = JSON.stringify(filters)
  const quickInfo = quickState?.filterKey === filterKey ? quickState : null

  const runApply = async (items: UnitApplyItem[]) => {
    if (busy.current || items.length === 0) return
    if (items.length > UNIT_APPLY_LIMIT) {
      toast.error(`Mỗi lần ghi tối đa ${nf(UNIT_APPLY_LIMIT)} mã. Đang chọn ${nf(items.length)} mã, bỏ bớt rồi ghi.`)
      return
    }
    const ok = await confirm({
      title: 'Ghi đơn vị',
      message: `Ghi đơn vị cho ${nf(items.length)} mã${
        quickInfo && quickInfo.total > items.length ? ` trong ${nf(quickInfo.total)} mã một đơn vị khớp bộ lọc` : ''
      }.${
        quickInfo && quickInfo.warned > 0
          ? ` ${nf(quickInfo.warned)} mã một đơn vị có cảnh báo đóng gói không được chọn nhanh, chọn tay nếu cần.`
          : ''
      } Sau khi ghi, đổi đơn vị của mã đã có tồn kho sẽ bị chặn. Ghi?`,
      confirmLabel: 'Ghi',
      tone: 'default',
    })
    if (!ok) return
    busy.current = true
    try {
      const written = await apply.mutateAsync({ items, filters })
      setResult(written)
      setPick(EMPTY_PICK)
      setQuickInfo(null)
      setImporting(false)
    } catch (err) {
      toast.error(extractErrorMessage(err))
    } finally {
      busy.current = false
    }
  }

  const onSave = () => {
    const { items, missing } = collectApply(pick)
    if (missing > 0) {
      toast.error(`${nf(missing)} mã chưa chọn đơn vị. Chọn đơn vị hoặc bỏ tick các mã đó.`)
      return
    }
    void runApply(items)
  }

  const onQuickPick = async () => {
    try {
      const picked = await quickPick.mutateAsync(filters)
      setPick((state) => addQuickPick(state, picked.items))
      //  Dòng đếm `summary.one` không theo ô Kiểu dòng; lọc Nhiều đơn vị / Có cảnh báo / Chưa mua thì Chọn nhanh vốn không lấy
      //  mã nào, không có gì là *bị bỏ vì cảnh báo* (R2 rà gộp 25/12).
      const countsWarned = !filters.kind || filters.kind === 'one'
      setQuickInfo({
        total: picked.total,
        warned: countsWarned ? Math.max(0, (data?.summary.one ?? 0) - picked.total) : 0,
        filterKey,
      })
      if (picked.items.length === 0) toast.info('Không có mã một đơn vị nào để chọn nhanh theo bộ lọc này.')
      else
        toast.success(
          picked.total > picked.items.length
            ? `Đã chọn ${nf(picked.items.length)} trong ${nf(picked.total)} mã một đơn vị.`
            : `Đã chọn ${nf(picked.items.length)} mã một đơn vị.`,
        )
    } catch (err) {
      toast.error(extractErrorMessage(err))
    }
  }

  const onFill = () => {
    const unitId = idOf(fillUnit)
    if (!unitId) return
    const { state, filled } = fillSelected(pick, unitId)
    setPick(state)
    const kept = pick.selected.size - filled
    toast.success(
      kept > 0
        ? `Đã điền cho ${nf(filled)} mã; giữ nguyên ${nf(kept)} mã đã tự chọn.`
        : `Đã điền cho ${nf(filled)} mã.`,
    )
  }

  const pickCell = (row: UnitSuggestionRow) => (
    <UnitPickCell
      value={shownUnit(pick, row.product_id, row.suggested_unit_id)}
      units={units}
      preferred={preferredUnits(row)}
      productCode={row.code}
      onChange={(unitId) => setPick((state) => pickManual(state, row.product_id, unitId))}
    />
  )

  const columns = useMemo<DataTableColumn<UnitSuggestionRow>[]>(() => {
    const onPage = rows.filter((row) => pick.selected.has(row.product_id)).length
    const base: DataTableColumn<UnitSuggestionRow>[] = [
      {
        key: 'code',
        header: 'Mã',
        width: 170,
        cell: (row) => (
          <span className="whitespace-nowrap" title={row.code}>
            {row.code}
          </span>
        ),
      },
      {
        key: 'name',
        header: 'Tên',
        minWidth: 200,
        wrap: true,
        cell: (row) => (
          <div>
            <p>{row.name}</p>
            {!row.is_active && <p className="text-xs text-muted-foreground">Ngưng dùng</p>}
            {row.unit_text && (
              <p className="text-xs text-muted-foreground">Chữ đang ghi: {row.unit_text}, chưa khớp danh mục</p>
            )}
          </div>
        ),
      },
      { key: 'item_group', header: 'Phân loại hàng', width: 150, wrap: true, cell: (row) => row.item_group || '' },
      {
        key: 'suggestion',
        header: 'Đơn vị gợi ý',
        width: 150,
        wrap: true,
        cell: (row) =>
          row.kind === 'none' ? (
            <span className="text-muted-foreground">{suggestionText(row)}</span>
          ) : (
            <span className="font-medium">{suggestionText(row)}</span>
          ),
      },
      {
        key: 'reason',
        header: 'Lý do',
        minWidth: 240,
        wrap: true,
        cell: (row) => (
          <div>
            <p>{row.reason}</p>
            {row.warnings.map((warning) => (
              <p key={warning} className="mt-0.5 flex items-start gap-1 text-xs text-amber-700 dark:text-amber-400">
                <TriangleAlert className="mt-0.5 size-3 shrink-0" aria-hidden />
                {warning}
              </p>
            ))}
          </div>
        ),
      },
    ]
    if (!canWrite) return base
    return [
      createSelectionColumn<UnitSuggestionRow>({
        getRowId: (row) => row.product_id,
        selectedIds: pick.selected,
        onToggleRow: (id) => {
          const row = rows.find((item) => item.product_id === id)
          setPick((state) => toggleRow(state, id, row?.suggested_unit_id ?? null))
        },
        onToggleAllOnPage: () => setPick((state) => toggleRows(state, rows)),
        allOnPageSelected: rows.length > 0 && onPage === rows.length,
        someOnPageSelected: onPage > 0 && onPage < rows.length,
        getRowLabel: (row) => row.code,
      }),
      ...base,
      { key: 'chosen', header: 'Đơn vị chọn', width: 150, hideable: false, cell: pickCell },
    ]
    //  `pickCell` đọc `pick` và `units`, đã có trong danh sách phụ thuộc.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [rows, pick, units, canWrite])

  const selectedCount = pick.selected.size

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Mã chưa có đơn vị"
        //  Rà U5: dòng đếm đứng ở chỗ mô tả để bảng có thêm chỗ ở màn 1024. Câu giải thích dài nằm ở bài HDSD.
        description={
          <span aria-live="polite">
            {data ? summaryText(data.summary) : 'Đang đếm các mã chưa có đơn vị…'} Máy gợi ý theo các lần đã mua, chỉ
            ghi khi bạn bấm Ghi đơn vị.
          </span>
        }
        actions={
          <>
            <HelpArticleButton article="unitSuggestion" />
            <Button
              type="button"
              variant="outline"
              onClick={() => unitSuggestionApi.exportFile(filters).catch((err) => toast.error(extractErrorMessage(err)))}
            >
              <Download />
              Xuất Excel
            </Button>
            {canImport && (
              <Button type="button" variant="outline" onClick={() => setImporting(true)}>
                <FileUp />
                Nhập Excel
              </Button>
            )}
          </>
        }
      />
      <Card className="flex min-h-0 flex-1 flex-col gap-2 p-3">
        {result && <ApplyResult result={result} onClose={() => setResult(null)} />}
        {canWrite && (
          <div className="flex flex-wrap items-center gap-2 rounded-md border bg-muted/40 px-2 py-1.5 text-sm">
            <span className="font-medium">Đã chọn {nf(selectedCount)} mã</span>
            <Button type="button" size="sm" variant="outline" disabled={quickPick.isPending} onClick={onQuickPick}>
              {quickPick.isPending ? <Loader2 className="animate-spin" /> : <ListChecks />}
              Chọn nhanh các mã một đơn vị
            </Button>
            <div className="flex items-center gap-1.5">
              <SearchSelect
                value={fillUnit}
                onChange={setFillUnit}
                options={units.map((unit) => ({ value: String(unit.id), label: unit.name }))}
                placeholder="Điền cho các dòng đã tick"
                searchPlaceholder="Tìm đơn vị…"
                ariaLabel="Điền cho các dòng đã tick"
                size="sm"
                className="w-44"
              />
              <Button type="button" size="sm" variant="outline" disabled={!fillUnit || selectedCount === 0} onClick={onFill}>
                Áp dụng
              </Button>
            </div>
            <div className="ml-auto flex items-center gap-2">
              {selectedCount > 0 && (
                <Button
                  type="button"
                  size="sm"
                  variant="ghost"
                  onClick={() => {
                    setPick(EMPTY_PICK)
                    setQuickInfo(null)
                  }}
                >
                  Bỏ chọn
                </Button>
              )}
              <Button type="button" size="sm" disabled={selectedCount === 0 || apply.isPending} onClick={onSave}>
                {apply.isPending ? <Loader2 className="animate-spin" /> : <Save />}
                Ghi đơn vị
              </Button>
            </div>
          </div>
        )}
        <DataTable
          columns={columns}
          rows={rows}
          getRowId={(row) => row.product_id}
          isLoading={isLoading}
          isError={isError}
          errorMessage={isError ? extractErrorMessage(error) : undefined}
          emptyMessage={filtering ? 'Không có mã nào khớp bộ lọc.' : 'Mọi mã quản tồn đã có đơn vị.'}
          storageKey="inventory.unit-suggestions"
          //  Dòng không có `id` nên bảng tự bỏ cột ID, nhưng chỉ sau khi dữ liệu về: lúc tải cột ID hiện rồi biến (rà U4).
          idColumn={false}
          onRowClick={setOpened}
          fillHeight
          filtersActive={filtering}
          onResetFilters={() => {
            setKeyword('')
            clearUrlParams(FILTER_KEYS)
          }}
          rowClassName={(row) => (pick.selected.has(row.product_id) ? 'odd:bg-row-selected even:bg-row-selected' : undefined)}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'mã',
          }}
          toolbar={
            <>
              <SearchField
                value={keyword}
                onChange={setKeyword}
                placeholder="Tìm mã hoặc tên hàng…"
                placeholderShort="Tìm mã…"
                aria-label="Tìm mã hoặc tên hàng"
                className="md:max-w-xs md:min-w-48"
              />
              {showGroupFilter && (
                <Select value={itemGroup} onValueChange={setItemGroup}>
                  <SelectTrigger className="h-9 w-full text-xs md:w-auto md:min-w-40" aria-label="Phân loại hàng">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value={ALL}>Phân loại hàng: Tất cả</SelectItem>
                    {groupNames.map((name) => (
                      <SelectItem key={name} value={name}>
                        {name}
                      </SelectItem>
                    ))}
                    {/*  Nhóm trên URL không có trong danh sách (gõ tay, hoặc danh sách chưa về): vẫn hiện để ô không trống. */}
                    {itemGroup !== ALL && !groupNames.includes(itemGroup) && (
                      <SelectItem value={itemGroup}>{itemGroup}</SelectItem>
                    )}
                  </SelectContent>
                </Select>
              )}
              <Select value={filters.kind ?? ALL} onValueChange={setKind}>
                <SelectTrigger className="h-9 w-full text-xs md:w-auto md:min-w-40" aria-label="Kiểu dòng">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Kiểu dòng: Tất cả</SelectItem>
                  {KIND_OPTIONS.map((option) => (
                    <SelectItem key={option.value} value={option.value}>
                      {option.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              {canReadUnits && (
                <SearchSelect
                  value={unitFilter}
                  onChange={setUnitFilter}
                  options={units.map((unit) => ({ value: String(unit.id), label: unit.name }))}
                  placeholder="Đơn vị gợi ý: Tất cả"
                  searchPlaceholder="Tìm đơn vị…"
                  ariaLabel="Đơn vị gợi ý"
                  clearable
                  className="w-full md:w-48"
                />
              )}
              <div className="flex items-center gap-1.5">
                <Checkbox
                  id="unit-suggest-inactive"
                  checked={inactive === '1'}
                  onCheckedChange={(checked) => setInactive(checked === true ? '1' : '')}
                />
                <Label htmlFor="unit-suggest-inactive" className="text-xs font-normal">
                  Hiện cả mã ngưng dùng
                </Label>
              </div>
            </>
          }
        />
        {isPlaceholderData && <span className="sr-only">Đang tải trang mới</span>}
      </Card>
      {opened && (
        <UnitSuggestionDialog
          key={opened.product_id}
          row={opened}
          onClose={() => setOpened(null)}
          pickCell={canWrite ? pickCell(opened) : <span>{suggestionText(opened)}</span>}
        />
      )}
      {importing && <UnitImportDialog onClose={() => setImporting(false)} onApply={(items) => void runApply(items)} />}
    </PageContainer>
  )
}

/** Kết quả một lần ghi (plan mục 3.5 bước 4, 5). */
function ApplyResult({ result, onClose }: { result: UnitApplyResult; onClose: () => void }) {
  //  Còn lần nhận chưa sang sổ được (máy chủ f41d10c21): tô vàng, người dùng cần biết việc chưa xong hẳn.
  const pending = (result.receipt_sync?.pending ?? 0) > 0
  return (
    <div
      className={cn(
        'rounded-md border p-3 text-sm',
        pending ? 'border-amber-500/50 bg-amber-500/10' : 'border-emerald-500/40 bg-emerald-500/5',
      )}
      role="status"
    >
      <div className="flex items-start justify-between gap-2">
        <p>
          {result.message?.trim() || `Đã ghi ${nf(result.written)} mã.`}
          {result.remaining.one > 0 && ` Còn ${nf(result.remaining.one)} mã một đơn vị theo bộ lọc này.`}
        </p>
        <Button type="button" size="sm" variant="ghost" className="h-7" onClick={onClose}>
          Đóng
        </Button>
      </div>
      {result.skipped.length > 0 && <p className="mt-1">Bỏ qua {nf(result.skipped.length)} mã:</p>}
      {result.skipped.length > 0 && (
        <ul className="mt-1 list-disc space-y-0.5 pl-5">
          {result.skipped.map((item) => (
            <li key={item.code}>
              {item.code}: {item.reason}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
