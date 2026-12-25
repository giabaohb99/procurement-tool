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

/** Hai bản nháp ngăn riêng gửi đi giống hệt nhau (so đúng phần `SiteSubIn` máy chủ nhận, bỏ khóa và ngăn đã tắt). */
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

/** `SiteCreate`: mã mới viết hoa; `subs` là ngăn riêng đang bật (điền sẵn theo mẫu). Máy chủ tự thêm ngăn Dùng được. */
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
 * Màn 4 Thêm / sửa kho (bao-CR-810, bản phác 9; rút gọn kho con theo bản phác 16/12 khung 3): thông tin kho, địa chỉ và liên hệ,
 * ngăn riêng.
 *
 * KHÔNG có ô *Thuộc kho tổng*, *Là kho tổng*, *Là kho lỗi*, *Dùng sổ kho*: mọi kho vật lý thuộc Kho tổng, có tính hay không do
 * loại ngăn quyết định, sổ kho do máy bật. Không có nút *Xóa kho* (D7): kho vật lý chỉ ngừng dùng. Hàng dùng được của mọi Loại
 * mã nằm chung ở kho, không phải khai; hộp chỉ còn ba công tắc Lỗi, Chờ hủy, Giữ hộ (bật sẵn theo loại địa điểm khi thêm kho,
 * đổi loại thì điền lại). Mã kế toán (Misa) khai một lần ở kho vật lý. Máy chủ từ chối (ví dụ tắt ngăn còn hàng) thì câu của
 * máy chủ hiện ngay trong hộp.
 */
export function SiteFormDialog({ open, site, onOpenChange, onSaved }: SiteFormDialogProps) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng" className="max-h-[92dvh] w-[96vw] overflow-y-auto sm:max-w-5xl">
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
  //  Câu 400 của máy chủ về công ty (3b5145eaf: kho đã có công ty mà ngăn đã có phiếu thì không đổi, không bỏ được).
  const [companyError, setCompanyError] = useState<string | null>(null)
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

  const validate = (): string[] => {
    const found: string[] = []
    const code = form.code.trim()
    if (!code) found.push('Chưa có mã kho.')
    else if (isNew && !isPlainCode(code)) found.push(`Mã kho: ${PLAIN_CODE_MESSAGE}.`)
    if (!form.name.trim()) found.push('Chưa có tên kho.')
    if (isNew && isProcessor && !form.supplier_id) found.push('Nơi gia công phải chọn nhà cung cấp gia công.')
    const email = form.contact_email.trim()
    if (email && !EMAIL_PATTERN.test(email)) found.push('Email chưa đúng dạng, ví dụ kho@dego.vn.')
    found.push(...validateSubDrafts(subs))
    return found
  }

  const handleSave = async () => {
    //  Chặn bấm đúp bằng ref: `isPending` chỉ đổi ở lần vẽ sau (bẫy biểu mẫu thứ tư).
    if (saving.current) return
    const found = validate()
    setErrors(found)
    setCompanyError(null)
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
      const status = (error as { response?: { status?: number } } | null)?.response?.status
      //  Lưu thông tin kho bị từ chối 400 trong lúc có đổi công ty: câu của máy chủ hiện ngay dưới ô Công ty.
      if (!isNew && !siteDone && status === 400 && form.company_id !== (site.company_id ?? null)) {
        setCompanyError(message)
        setErrors([])
        return
      }
      const failed = subOps[opsDone]
      const row = failed && subs.find((draft) => draft.key === failed.key)
      setErrors([
        !siteDone
          ? `Chưa lưu được thông tin kho: ${message}`
          : row
            ? `Ngăn ${row.name.trim() || row.code.trim() || 'mới'}: ${message}`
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

  //  Hộp Thêm kho: đổi loại địa điểm thì ngăn riêng điền lại theo mẫu của loại mới (tệp 05 mục 4.4). Đã sửa khác mẫu thì hỏi
  //  trước, mặc định Không (G4 của lượt rà phần B, A1 chốt): chọn nhầm loại không được xóa mất công người dùng sửa.
  const changeSiteType = async (type: number) => {
    const untouched = isSameSubTable(subs, buildTemplateDrafts(form.warehouse_type))
    if (!untouched) {
      const refill = await confirm({
        title: 'Điền lại ngăn riêng?',
        message: `Ngăn riêng đã sửa. Điền lại theo mẫu ${labelOf(WAREHOUSE_TYPE, String(type))} sẽ bỏ hết chỗ đã sửa.`,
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
            ? 'Kho mới thuộc Kho tổng. Hàng dùng được của mọi Loại mã nằm chung ở kho; ngăn riêng bật sẵn theo loại địa điểm.'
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
          hint={
            isNew
              ? 'Các ngăn dùng công ty của kho này.'
              : 'Các ngăn dùng công ty của kho này. Kho chưa có công ty thì gắn được bất cứ lúc nào; kho đã có công ty mà ngăn đã có phiếu thì không đổi, không bỏ được.'
          }
          value={form.company_id ?? null}
          onChange={(value) => {
            setCompanyError(null)
            set('company_id', value)
          }}
          error={companyError}
          options={companyOptions}
          currentLabel={site?.company_name}
          placeholder="Chọn công ty"
        />
        <Field label="Mã kho kế toán (Misa)" htmlFor="site-misa" hint="Một mã cho cả kho vật lý.">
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
        <h3 className="text-sm font-semibold">Ngăn riêng của kho</h3>
        <p className="text-xs text-muted-foreground">
          Hàng dùng được của mọi Loại mã nằm chung ở kho này, không cần khai. Chỉ bật các ngăn riêng dưới đây khi kho cần; hàng vào
          ra các ngăn này phải có phiếu.
        </p>
        <SubWarehouseEditor
          drafts={subs}
          onChange={setSubs}
          //  N1: máy chủ đòi `warehouse.create` để thêm kho con của kho đã có. Kho mới chưa lưu gì.
          canCreate={isNew || can('warehouse', 'create')}
        />
        {/* G9: mẫu chỉ có nghĩa lúc tạo kho. */}
        {isNew && (
          <p className="text-xs text-muted-foreground">
            Mẫu khi tạo kho mới:{' '}
            {SUB_TEMPLATES.map((item, index) => (
              <span key={item.siteType} className={cn(item === template && 'font-semibold text-foreground')}>
                {index > 0 && '; '}
                {labelOf(WAREHOUSE_TYPE, String(item.siteType))} bật {item.subs.map((sub) => sub.name).join(', ')}
              </span>
            ))}
            . Kho cảng và Đang vận chuyển là kho hệ thống, không tạo bằng hộp này.
          </p>
        )}
      </div>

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
