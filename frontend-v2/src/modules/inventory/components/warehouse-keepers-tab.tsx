import { Loader2, Trash2, UserPlus } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { SearchSelect, type SearchSelectOption } from '@/shared/ui/search-select'
import { useSiteKeeperMutations, useSiteKeepers } from '../hooks/use-site-keepers'
import { useStockCompanies, useUserSearch } from '../hooks/use-stock-catalog'
import type { WarehouseKeeper } from '../types/warehouse-site'
import { formatKeeperPlace } from '../utils/site-keepers'

/** Mốc *mọi công ty* của ô chọn công ty — gửi `company_id = null`. Không dùng `0` (bẫy bảng có bộ lọc). */
const ANY_COMPANY = 'any'
const NOTE_MAX = 255

/**
 * Bảng *Thủ kho* của một kho vật lý (tài liệu Kho 03 mục 4.1; bao-CR-810 cụm b): ai được giao kho này để ghi lần nhận ở màn
 * *Nhận hàng theo ĐMH*. Chỉ gán theo kho vật lý (gồm mọi kho con); dòng gán cũ còn ở kho con ghi rõ tên kho con và gỡ được ở
 * đây. Xem cần `role.read`; gán, gỡ cần `role.write` (gán người là việc phân quyền, không thêm khóa quyền mới).
 */
export function WarehouseKeepersTab({ warehouse }: { warehouse: { id: number; code: string } }) {
  const { can } = usePermission()
  const canWrite = can('role', 'write')
  const { data, isLoading, isError } = useSiteKeepers(warehouse.id, { enabled: can('role', 'read') })
  const { remove } = useSiteKeeperMutations(warehouse.id)
  //  Luật D16 (bao-CR-810): bảng không có cột Thao tác. Bấm (hoặc Enter) vào một dòng là CHỌN dòng đó; nút *Gỡ khỏi kho*
  //  nằm ở thanh trên đầu bảng, tác động lên dòng đang chọn. Dòng đã gỡ biến khỏi danh sách nên lựa chọn tự rơi về rỗng.
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const selected = data?.find((k) => k.id === selectedId) ?? null
  //  Chặn bấm đúp ngay trong tick (`isPending` chỉ đúng ở lượt vẽ sau): một lần gỡ, một hộp xác nhận, một request.
  const removing = useRef(false)

  const columns = useMemo<DataTableColumn<WarehouseKeeper>[]>(
    () => [
      { key: 'user_name', header: 'Thủ kho', width: 240, hideable: false, cell: (k) => keeperName(k) },
      { key: 'warehouse_name', header: 'Gán ở', width: 220, wrap: true, cell: (k) => formatKeeperPlace(k, warehouse.id) },
      { key: 'company_name', header: 'Nhận hàng của công ty', width: 240, wrap: true, cell: (k) => k.company_name },
      { key: 'note', header: 'Ghi chú', width: 260, wrap: true, cell: (k) => k.note },
    ],
    [warehouse.id],
  )

  const removeSelected = async (keeper: WarehouseKeeper) => {
    if (removing.current) return
    removing.current = true
    try {
      const ok = await confirm({
        title: `Gỡ ${keeper.user_name || 'thủ kho'} khỏi kho ${warehouse.code}?`,
        message: 'Người này sẽ không còn thấy đơn mua hàng về kho này ở màn Nhận hàng theo ĐMH.',
        confirmLabel: 'Gỡ',
      })
      if (!ok) return
      await remove.mutateAsync(keeper.id)
      toast.success('Đã gỡ thủ kho')
      setSelectedId(null)
    } catch {
      //  Lỗi máy chủ đã hiện qua bộ báo lỗi chung của TanStack Query; ở đây chỉ để khỏi treo lời hứa.
    } finally {
      removing.current = false
    }
  }

  return (
    <Card className="gap-4 p-4">
      {canWrite && <KeeperAddForm warehouseId={warehouse.id} />}
      {canWrite && (data?.length ?? 0) > 0 && (
        <div className="flex min-h-8 flex-wrap items-center gap-2 text-sm" aria-live="polite">
          {selected ? (
            <>
              <span>
                Đã chọn <b>{keeperName(selected)}</b>
                <span className="text-muted-foreground"> · {formatKeeperPlace(selected, warehouse.id)}</span>
              </span>
              <Button
                type="button"
                variant="outline"
                size="sm"
                className="text-destructive"
                aria-label={`Gỡ ${keeperName(selected)} khỏi kho`}
                disabled={remove.isPending}
                onClick={() => void removeSelected(selected)}
              >
                <Trash2 className="size-4" />
                Gỡ khỏi kho
              </Button>
              <Button type="button" variant="ghost" size="sm" onClick={() => setSelectedId(null)}>
                Bỏ chọn
              </Button>
            </>
          ) : (
            <span className="text-muted-foreground">Bấm vào một dòng để chọn thủ kho cần gỡ khỏi kho.</span>
          )}
        </div>
      )}
      <DataTable
        columns={columns}
        rows={data}
        getRowId={(k) => k.id}
        isLoading={isLoading}
        isError={isError}
        storageKey="inventory.warehouse.keepers"
        emptyMessage="Kho này chưa giao cho thủ kho nào."
        onRowClick={canWrite ? (k) => setSelectedId((current) => (current === k.id ? null : k.id)) : undefined}
        rowKeyboardOpen={canWrite}
        rowClassName={(k) => (k.id === selectedId ? 'odd:bg-primary/10 even:bg-primary/10' : undefined)}
      />
    </Card>
  )
}

function keeperName(keeper: WarehouseKeeper): string {
  return keeper.user_name || `Tài khoản #${keeper.user_id}`
}

function KeeperAddForm({ warehouseId }: { warehouseId: number }) {
  const { can } = usePermission()
  const { add } = useSiteKeeperMutations(warehouseId)
  const [userId, setUserId] = useState('')
  const [companyId, setCompanyId] = useState(ANY_COMPANY)
  const [note, setNote] = useState('')
  const [keyword, setKeyword] = useState('')
  //  Câu lỗi của máy chủ (Kho tổng, kho hệ thống: 400; trùng: 409) hiện nguyên văn dưới ô gán.
  const [failure, setFailure] = useState('')
  //  Đổi ô chọn là bắt đầu lần gán mới: câu lỗi của lần trước tắt, khỏi treo dưới lựa chọn đã khác.
  const pickUser = (value: string) => {
    setUserId(value)
    setFailure('')
  }
  const pickCompany = (value: string) => {
    setCompanyId(value || ANY_COMPANY)
    setFailure('')
  }
  const debounced = useDebouncedValue(keyword)
  const inFlight = useRef(false)
  //  Hai danh mục mượn: tắt khi thiếu quyền đọc để khỏi ăn toast 403.
  const { data: users } = useUserSearch(debounced, { enabled: can('user', 'read') })
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })

  const userOptions: SearchSelectOption[] = (users?.items ?? []).map((user) => ({
    value: String(user.id),
    label: user.full_name || user.username || `Tài khoản #${user.id}`,
    hint: user.code || user.username,
  }))
  const companyOptions: SearchSelectOption[] = [
    { value: ANY_COMPANY, label: 'Mọi công ty' },
    ...(companies?.items ?? []).map((company) => ({ value: String(company.id), label: company.name })),
  ]

  const submit = async () => {
    if (!userId || inFlight.current) return
    inFlight.current = true
    setFailure('')
    try {
      await add.mutateAsync({
        user_id: Number(userId),
        company_id: companyId === ANY_COMPANY ? null : Number(companyId),
        note: note.trim(),
      })
      toast.success('Đã gán thủ kho')
      setUserId('')
      setNote('')
    } catch (error) {
      setFailure(extractErrorMessage(error))
    } finally {
      inFlight.current = false
    }
  }

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-end gap-3">
        <div className="space-y-1.5">
          <Label htmlFor="keeper-user">Tài khoản thủ kho</Label>
          <SearchSelect
            id="keeper-user"
            value={userId}
            onChange={pickUser}
            options={userOptions}
            placeholder="Chọn tài khoản"
            searchPlaceholder="Tìm tên, mã tài khoản…"
            emptyMessage="Không tìm thấy tài khoản nào."
            onSearchChange={setKeyword}
            className="w-64"
          />
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="keeper-company">Nhận hàng của công ty</Label>
          <SearchSelect
            id="keeper-company"
            value={companyId}
            onChange={pickCompany}
            options={companyOptions}
            searchPlaceholder="Tìm công ty…"
            className="w-56"
          />
        </div>
        <div className="min-w-48 flex-1 space-y-1.5">
          <Label htmlFor="keeper-note">Ghi chú</Label>
          <Input id="keeper-note" maxLength={NOTE_MAX} value={note} onChange={(event) => setNote(event.target.value)} />
        </div>
        <Button type="button" disabled={!userId || add.isPending} onClick={() => void submit()}>
          {add.isPending ? <Loader2 className="size-4 animate-spin" /> : <UserPlus className="size-4" />}
          Gán thủ kho
        </Button>
      </div>
      {failure && (
        <p role="alert" className="text-sm text-destructive">
          {failure}
        </p>
      )}
    </div>
  )
}
