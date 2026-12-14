import { useRef, useState, type ReactNode } from 'react'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { labelOf, WAREHOUSE_TYPE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import { isPlainCode, PLAIN_CODE_MESSAGE } from '@/shared/crud'
import { useDebouncedValue } from '@/shared/hooks/use-debounced-value'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Switch } from '@/shared/ui/switch'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { SUB_KIND_STYLE } from '../config/sub-warehouse-kind-style'
import { useItemGroupOptions } from '../hooks/use-inventory-catalog'
import { useStockCompanies, useSupplierById, useSupplierSearch } from '../hooks/use-stock-catalog'
import { useSaveWarehouseSite } from '../hooks/use-warehouse-sites'
import type { SiteCreatePayload, SiteUpdatePayload, SubWarehouse, WarehouseSite } from '../types/warehouse-site'
import {
  buildTemplateDrafts,
  diffSubWarehouses,
  SUB_TEMPLATES,
  toSiteSubPayloads,
  toSubDraft,
  validateSubDrafts,
  type SubSaveOperation,
  type SubWarehouseDraft,
} from '../utils/sub-warehouse-draft'
import { RefSelectField } from './ref-select-field'
import { SubWarehouseEditor } from './sub-warehouse-editor'

/** Ba loại địa điểm tạo được bằng hộp này; hai kho hệ thống do máy tạo. Nhãn lấy từ bộ mã. */
const SITE_KIND_CODES = [WAREHOUSE_TYPE_CODE.COMPANY, WAREHOUSE_TYPE_CODE.PROCESSOR, WAREHOUSE_TYPE_CODE.TRADING]

/** Mọi ô của hộp; lúc gửi tách ra `SiteCreate` (không có *Đang dùng*) hoặc `SiteUpdate` (không có mã, loại địa điểm). */
type SiteForm = SiteCreatePayload & { is_active: boolean }

/** Cùng mẫu email máy chủ nhận (`OptEmail`): trống hoặc dạng a@b.c. */
const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/

/** Hai bảng nháp gửi đi giống hệt nhau (so đúng phần `SiteSubIn` máy chủ nhận, bỏ khóa dòng và dòng đã xóa). */
function isSameSubTable(a: SubWarehouseDraft[], b: SubWarehouseDraft[]): boolean {
  return JSON.stringify(toSiteSubPayloads(a)) === JSON.stringify(toSiteSubPayloads(b))
}

function toForm(site: WarehouseSite | null): SiteForm {
  return {
    code: site?.code ?? '',
    name: site?.name ?? '',
    warehouse_type: site?.warehouse_type || WAREHOUSE_TYPE_CODE.COMPANY,
    company_id: site?.company_id ?? null,
    supplier_id: site?.supplier_id ?? null,
    misa_code: site?.misa_code ?? '',
    alias: site?.alias ?? '',
    address: site?.address ?? '',
    ward: site?.ward ?? '',
    province: site?.province ?? '',
    contact_name: site?.contact_name ?? '',
    contact_phone: site?.contact_phone ?? '',
    contact_email: site?.contact_email ?? '',
    receiving_hours: site?.receiving_hours ?? '',
    note: site?.note ?? '',
    is_active: site?.is_active ?? true,
  }
}

/** Phần chung của hai thân gửi: gọn khoảng trắng, nhà cung cấp gia công chỉ giữ khi là nơi gia công. */
function buildCommonPayload(form: SiteForm) {
  const trim = (value: string) => value.trim()
  return {
    name: trim(form.name),
    company_id: form.company_id,
    supplier_id: form.warehouse_type === WAREHOUSE_TYPE_CODE.PROCESSOR ? form.supplier_id : null,
    misa_code: trim(form.misa_code),
    alias: form.alias
      .split(',')
      .map((code) => code.trim())
      .filter(Boolean)
      .join(','),
    address: trim(form.address),
    ward: trim(form.ward),
    province: trim(form.province),
    contact_name: trim(form.contact_name),
    contact_phone: trim(form.contact_phone),
    contact_email: trim(form.contact_email),
    receiving_hours: trim(form.receiving_hours),
    note: trim(form.note),
  }
}

/** `SiteCreate`: mã mới viết hoa; `subs` là bảng kho con trong hộp (điền sẵn theo mẫu, người dùng sửa trước khi lưu). */
function buildCreatePayload(form: SiteForm, subs: SubWarehouseDraft[]): SiteCreatePayload {
  return {
    ...buildCommonPayload(form),
    code: form.code.trim().toUpperCase(),
    warehouse_type: form.warehouse_type,
    subs: toSiteSubPayloads(subs),
  }
}

/** `SiteUpdate`: không gửi mã, loại địa điểm (máy chủ không cho đổi). */
function buildUpdatePayload(form: SiteForm): SiteUpdatePayload {
  return { ...buildCommonPayload(form), is_active: form.is_active }
}

interface SiteFormDialogProps {
  open: boolean
  /** Kho đang sửa; `null` là thêm kho mới. */
  site: WarehouseSite | null
  onOpenChange: (open: boolean) => void
  onSaved?: (site: WarehouseSite) => void
}

/**
 * Màn 4 Thêm / sửa kho (bao-CR-810, bản phác 9): thông tin kho, địa chỉ và liên hệ, bảng kho con, mẫu kho con.
 *
 * KHÔNG có ô *Thuộc kho tổng*, *Là kho tổng*, *Là kho lỗi*, *Dùng sổ kho*: mọi kho vật lý thuộc Kho tổng, có tính hay không do
 * loại kho con quyết định, sổ kho do máy bật. Không có nút *Xóa kho* (D7): kho vật lý chỉ ngừng dùng. Thêm kho mới thì bảng kho
 * con điền sẵn theo mẫu của loại địa điểm (đổi loại thì điền lại), sửa được rồi gửi cùng lần tạo; sửa kho thì sửa bảng kho con
 * ngay trong hộp, bấm *Lưu* một lần.
 */
export function SiteFormDialog({ open, site, onOpenChange, onSaved }: SiteFormDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[92dvh] w-[96vw] overflow-y-auto sm:max-w-5xl">
        {/* Dựng lại ruột mỗi lần mở để biểu mẫu lấy đúng kho đang chọn, không giữ chữ của lần trước. */}
        {open && (
          <SiteFormBody key={site?.id ?? 'new'} site={site} onClose={() => onOpenChange(false)} onSaved={onSaved} />
        )}
      </DialogContent>
    </Dialog>
  )
}

function SiteFormBody({
  site,
  onClose,
  onSaved,
}: {
  site: WarehouseSite | null
  onClose: () => void
  onSaved?: (site: WarehouseSite) => void
}) {
  const isNew = site === null
  const { can } = usePermission()
  const [form, setForm] = useState<SiteForm>(() => toForm(site))
  const [subs, setSubs] = useState<SubWarehouseDraft[]>(() =>
    site
      ? [...site.subs].sort((a, b) => a.sort_order - b.sort_order || a.id - b.id).map(toSubDraft)
      : buildTemplateDrafts(WAREHOUSE_TYPE_CODE.COMPANY),
  )
  /**
   * Kho con máy chủ ĐANG giữ, làm mốc so bảng nháp (C2 của lượt rà phần B). Lưu dừng giữa chừng (việc thứ n lỗi) thì các việc
   * trước đã ghi ở đây và ở bảng nháp ngay khi xong: dòng mới nhận id thật, dòng đã xóa rời bảng, nên bấm Lưu lần nữa chỉ gửi
   * phần còn lại. Chọn cách này thay vì nạp lại kho từ máy chủ: không thêm một lượt gọi, không làm mất chữ người dùng đang sửa
   * dở ở các dòng khác.
   */
  const [savedSubs, setSavedSubs] = useState<SubWarehouse[]>(() => site?.subs ?? [])
  const [errors, setErrors] = useState<string[]>([])
  const saving = useRef(false)
  const save = useSaveWarehouseSite()

  const set = <K extends keyof SiteForm>(key: K, value: SiteForm[K]) => setForm((current) => ({ ...current, [key]: value }))

  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })
  const companyOptions = (companies?.items ?? []).map((c) => ({ value: String(c.id), label: c.name, hint: c.code }))
  const canReadSupplier = can('supplier', 'read')
  const [supplierKeyword, setSupplierKeyword] = useState('')
  const debouncedSupplier = useDebouncedValue(supplierKeyword)
  const isProcessor = form.warehouse_type === WAREHOUSE_TYPE_CODE.PROCESSOR
  const { data: suppliers } = useSupplierSearch(debouncedSupplier, { enabled: canReadSupplier && isProcessor })
  const { data: currentSupplier } = useSupplierById(form.supplier_id, { enabled: canReadSupplier && isProcessor })

  //  Ô *Nhận phân loại hàng*: danh mục phân loại (cần `item_group.read`) gộp với tên phân loại máy chủ trả kèm kho con, để
  //  người thiếu quyền danh mục vẫn thấy đúng tên đang gắn.
  const { data: groupCatalog } = useItemGroupOptions({ enabled: can('item_group', 'read') })
  const itemGroups = mergeItemGroups(groupCatalog?.items ?? [], site?.subs ?? [])

  const validate = (): string[] => {
    const found: string[] = []
    const code = form.code.trim()
    if (!code) found.push('Chưa có mã kho.')
    else if (isNew && !isPlainCode(code)) found.push(`Mã kho: ${PLAIN_CODE_MESSAGE}.`)
    if (!form.name.trim()) found.push('Chưa có tên kho.')
    if (isNew && isProcessor && !form.supplier_id) found.push('Nơi gia công phải chọn nhà cung cấp gia công.')
    const email = form.contact_email.trim()
    if (email && !EMAIL_PATTERN.test(email)) found.push('Email chưa đúng dạng, ví dụ kho@dego.vn.')
    //  Thân tạo gửi bảng rỗng thì máy chủ lặng lẽ tạo theo mẫu: chặn ở đây cho người dùng biết. Kho cũ chưa có kho con vẫn sửa
    //  được phần thông tin.
    if (isNew && !subs.some((sub) => !sub.removed)) found.push('Kho phải có ít nhất một kho con.')
    found.push(...validateSubDrafts(subs))
    return found
  }

  const handleSave = async () => {
    //  Chặn bấm đúp bằng ref: `isPending` chỉ đổi ở lần vẽ sau (bẫy biểu mẫu thứ tư).
    if (saving.current) return
    const found = validate()
    setErrors(found)
    if (found.length > 0) return
    saving.current = true
    const subOps = isNew ? [] : diffSubWarehouses(savedSubs, subs)
    let siteDone = false
    let opsDone = 0
    try {
      const saved = isNew
        ? await save.mutateAsync({ siteId: null, site: buildCreatePayload(form, subs), subOps })
        : await save.mutateAsync({
            siteId: site.id,
            site: buildUpdatePayload(form),
            subOps,
            onSiteSaved: () => {
              siteDone = true
            },
            onSubSaved: (op, created) => {
              opsDone += 1
              applySavedStep(op, created)
            },
          })
      onSaved?.(saved)
      onClose()
    } catch (error) {
      //  N7: nêu ngay trong hộp phần nào chưa lưu được (thông báo chung ở góc màn vẫn hiện); hộp giữ nguyên để sửa tiếp.
      const message = extractErrorMessage(error)
      const failed = subOps[opsDone]
      const row = failed && subs.find((draft) => draft.key === failed.key)
      setErrors([
        !siteDone
          ? `Chưa lưu được thông tin kho: ${message}`
          : row
            ? `Kho con ${row.name.trim() || row.code.trim() || 'mới'}: ${message}`
            : message,
      ])
    } finally {
      saving.current = false
    }
  }

  /** Ghi một việc vừa xong vào mốc và bảng nháp (C2). */
  const applySavedStep = (op: SubSaveOperation, created: SubWarehouse | null) => {
    if (op.type === 'create') {
      if (!created) return
      setSavedSubs((current) => [...current, created])
      setSubs((current) => current.map((draft) => (draft.key === op.key ? { ...toSubDraft(created), key: op.key } : draft)))
    } else if (op.type === 'update') {
      setSavedSubs((current) => current.map((sub) => (sub.id === op.id ? { ...sub, ...op.payload } : sub)))
    } else {
      setSavedSubs((current) => current.filter((sub) => sub.id !== op.id))
      setSubs((current) => current.filter((draft) => draft.key !== op.key))
    }
  }

  //  Hộp Thêm kho: đổi loại địa điểm thì bảng kho con điền lại theo mẫu của loại mới (tệp 05 mục 4.4). Bảng đã sửa khác mẫu
  //  thì hỏi trước, mặc định Không (G4 của lượt rà phần B, A1 chốt): chọn nhầm loại không được xóa mất công người dùng sửa.
  const changeSiteType = async (type: number) => {
    const untouched = isSameSubTable(subs, buildTemplateDrafts(form.warehouse_type))
    if (!untouched) {
      const refill = await confirm({
        title: 'Điền lại bảng kho con?',
        message: `Bảng kho con đã sửa. Điền lại theo mẫu ${labelOf(WAREHOUSE_TYPE, String(type))} sẽ bỏ hết chỗ đã sửa.`,
        confirmLabel: 'Điền lại',
        cancelLabel: 'Không',
      })
      //  Không: giữ loại cũ và bảng cũ, để người dùng tự quyết đổi loại sau khi chép lại phần đã sửa.
      if (!refill) return
    }
    set('warehouse_type', type)
    setSubs(buildTemplateDrafts(type))
  }

  const template = SUB_TEMPLATES.find((item) => item.siteType === form.warehouse_type)

  return (
    <form
      className="space-y-4"
      //  Tắt bóng báo lỗi của trình duyệt cho ô email: câu lỗi tiếng Việt của màn hiện thay, cùng chỗ với lỗi khác.
      noValidate
      onSubmit={(event) => {
        event.preventDefault()
        void handleSave()
      }}
    >
      <DialogHeader>
        <DialogTitle>{isNew ? 'Thêm kho' : `Sửa kho: ${site.name}`}</DialogTitle>
        <DialogDescription>
          {isNew
            ? 'Kho mới thuộc Kho tổng. Máy tạo sẵn kho con theo mẫu của loại địa điểm; tạo xong đổi tên, thêm, bớt tùy ý.'
            : 'Kho có phiếu rồi thì chỉ ngừng dùng, không xóa.'}
        </DialogDescription>
      </DialogHeader>

      <Section title="Thông tin kho">
        <Field label="Mã kho" htmlFor="site-code" hint={isNew ? 'Chữ không dấu và số viết liền. Khóa sau khi tạo.' : 'Khóa sau khi tạo.'}>
          {isNew ? (
            <Input id="site-code" value={form.code} onChange={(event) => set('code', event.target.value)} placeholder="VD: DEGOCT" />
          ) : (
            <ReadOnlyValue>{form.code}</ReadOnlyValue>
          )}
        </Field>
        <Field label="Tên kho" htmlFor="site-name">
          <Input id="site-name" value={form.name} onChange={(event) => set('name', event.target.value)} placeholder="VD: Nhà máy Dego Cần Thơ" />
        </Field>
        <Field label="Loại địa điểm" htmlFor="site-kind" hint={isNew ? undefined : 'Khóa sau khi tạo.'}>
          {isNew ? (
          <Select value={String(form.warehouse_type)} onValueChange={(value) => void changeSiteType(Number(value))}>
            <SelectTrigger id="site-kind" className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {SITE_KIND_CODES.map((code) => (
                <SelectItem key={code} value={String(code)}>
                  {labelOf(WAREHOUSE_TYPE, String(code))}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          ) : (
            <ReadOnlyValue>{site.warehouse_type_label || labelOf(WAREHOUSE_TYPE, String(form.warehouse_type))}</ReadOnlyValue>
          )}
        </Field>
        <RefSelectField
          id="site-company"
          label="Công ty"
          hint="Kho con dùng công ty của kho này."
          value={form.company_id ?? null}
          onChange={(value) => set('company_id', value)}
          options={companyOptions}
          currentLabel={site?.company_name}
          placeholder="Chọn công ty"
        />
        <Field label="Mã kho kế toán" htmlFor="site-misa" hint="Kho con để trống ô này thì dùng mã của kho vật lý.">
          <Input id="site-misa" value={form.misa_code} onChange={(event) => set('misa_code', event.target.value)} />
        </Field>
        <Field label="Mã liên kết" htmlFor="site-alias" hint="Mã cũ, tên gọi khác, cách nhau dấu phẩy.">
          <Input id="site-alias" value={form.alias} onChange={(event) => set('alias', event.target.value)} />
        </Field>
        {isProcessor && (
          <RefSelectField
            id="site-supplier"
            label="Nhà cung cấp gia công"
            hint="Nhà máy gia công đang giữ hàng của mình."
            value={form.supplier_id ?? null}
            onChange={(value) => set('supplier_id', value)}
            options={(suppliers?.items ?? []).map((s) => ({ value: String(s.id), label: s.name, hint: s.code }))}
            currentLabel={currentSupplier?.name ?? site?.supplier_name}
            placeholder="Chọn nhà cung cấp"
            onSearchChange={setSupplierKeyword}
          />
        )}
      </Section>

      <Section title="Địa chỉ và liên hệ">
        <Field label="Địa chỉ" htmlFor="site-address" wide>
          <Input id="site-address" value={form.address} onChange={(event) => set('address', event.target.value)} />
        </Field>
        <Field label="Phường / xã" htmlFor="site-ward">
          <Input id="site-ward" value={form.ward} onChange={(event) => set('ward', event.target.value)} />
        </Field>
        <Field label="Tỉnh / thành" htmlFor="site-province">
          <Input id="site-province" value={form.province} onChange={(event) => set('province', event.target.value)} />
        </Field>
        <Field label="Người nhận hàng" htmlFor="site-contact">
          <Input id="site-contact" value={form.contact_name} onChange={(event) => set('contact_name', event.target.value)} />
        </Field>
        <Field label="Điện thoại" htmlFor="site-phone">
          <Input id="site-phone" value={form.contact_phone} onChange={(event) => set('contact_phone', event.target.value)} />
        </Field>
        <Field label="Email" htmlFor="site-email">
          <Input id="site-email" type="email" value={form.contact_email} onChange={(event) => set('contact_email', event.target.value)} />
        </Field>
        <Field label="Giờ nhận hàng" htmlFor="site-hours">
          <Input
            id="site-hours"
            value={form.receiving_hours}
            onChange={(event) => set('receiving_hours', event.target.value)}
            placeholder="VD: 7:30 - 16:30, thứ 2 - thứ 7"
          />
        </Field>
        <Field label="Ghi chú giao hàng" htmlFor="site-note" hint="Hiện cho nhà cung cấp và tài xế khi giao tới kho này." wide>
          <Textarea id="site-note" rows={2} value={form.note} onChange={(event) => set('note', event.target.value)} />
        </Field>
      </Section>

      <div className="space-y-2 border-t pt-3">
        <h3 className="text-sm font-semibold">Kho con (mỗi kho con là một cột tồn của kho này)</h3>
        {isNew && (
          <p className="text-xs text-muted-foreground">
            Điền sẵn theo mẫu của loại địa điểm; đổi loại địa điểm thì bảng điền lại. Tạo xong đổi tên, thêm, bớt tùy ý.
          </p>
        )}
        <SubWarehouseEditor
          siteCode={form.code}
          siteMisaCode={form.misa_code}
          siteAlias={form.alias}
          drafts={subs}
          onChange={setSubs}
          itemGroups={itemGroups}
          isNew={isNew}
          //  N1: máy chủ đòi `warehouse.create` để thêm, `warehouse.delete` để xóa kho con của kho đã có. Kho mới chưa lưu gì.
          canCreate={isNew || can('warehouse', 'create')}
          canDelete={isNew || can('warehouse', 'delete')}
        />
      </div>

      {/* G9: bảng mẫu chỉ có nghĩa lúc tạo kho. */}
      {isNew && (
        <div className="space-y-2 border-t pt-3">
          <h3 className="text-sm font-semibold">Mẫu kho con khi tạo kho mới</h3>
          <table className="w-full text-xs">
            <thead>
              <tr className="text-left text-muted-foreground">
                <th className="py-1 pr-3 font-medium">Loại địa điểm</th>
                <th className="py-1 font-medium">Kho con máy tạo sẵn</th>
              </tr>
            </thead>
            <tbody>
              {SUB_TEMPLATES.map((item) => (
                <tr key={item.siteType} className={cn('border-t', item === template && 'font-semibold')}>
                  <td className="py-1 pr-3">{labelOf(WAREHOUSE_TYPE, String(item.siteType))}</td>
                  <td className="py-1">{item.subs.map((sub) => `${sub.name} (${SUB_KIND_STYLE[sub.kind].label})`).join(', ')}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="text-xs text-muted-foreground">
            Tạo xong người dùng đổi tên, thêm, bớt tùy ý. Kho cảng và Đang vận chuyển là kho hệ thống, không tạo bằng hộp này.
          </p>
        </div>
      )}

      {errors.length > 0 && (
        <ul className="space-y-1 rounded-md border border-destructive/40 bg-red-50 p-3 text-sm text-destructive dark:bg-red-950" role="alert">
          {errors.map((error) => (
            <li key={error}>{error}</li>
          ))}
        </ul>
      )}

      <DialogFooter className="items-center sm:justify-between">
        {isNew ? (
          <span />
        ) : (
          <label className="flex items-center gap-2 text-sm">
            <Switch checked={form.is_active} onCheckedChange={(on) => set('is_active', on)} aria-label="Đang dùng" />
            Đang dùng
          </label>
        )}
        <div className="flex gap-2">
          <Button type="button" variant="outline" onClick={onClose}>
            Hủy
          </Button>
          <Button type="submit" disabled={save.isPending}>
            Lưu
          </Button>
        </div>
      </DialogFooter>
    </form>
  )
}

/** Danh mục phân loại + phân loại đang gắn trên kho con (khi danh mục không nạp được), không trùng id, xếp theo tên. */
function mergeItemGroups(
  catalog: { id: number; name: string; code?: string }[],
  subs: WarehouseSite['subs'],
): { id: number; name: string; code?: string }[] {
  const byId = new Map(catalog.map((group) => [group.id, group]))
  for (const sub of subs) {
    sub.item_group_ids.forEach((id, index) => {
      if (!byId.has(id)) byId.set(id, { id, name: sub.item_group_names[index] ?? `Phân loại ${id}` })
    })
  }
  return [...byId.values()].sort((a, b) => a.name.localeCompare(b.name, 'vi'))
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="space-y-2 border-t pt-3">
      <h3 className="text-sm font-semibold">{title}</h3>
      <div className="grid gap-x-4 gap-y-3 md:grid-cols-2">{children}</div>
    </div>
  )
}

function Field({
  label,
  htmlFor,
  hint,
  wide,
  children,
}: {
  label: string
  htmlFor: string
  hint?: string
  wide?: boolean
  children: ReactNode
}) {
  return (
    <div className={cn('space-y-1.5', wide && 'md:col-span-2')}>
      <Label htmlFor={htmlFor}>{label}</Label>
      {children}
      {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
    </div>
  )
}
