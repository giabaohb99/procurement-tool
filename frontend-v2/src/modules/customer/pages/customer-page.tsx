import { useRef, useState, type ReactNode } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useQueryClient } from '@tanstack/react-query'
import { Save } from 'lucide-react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { DocumentComments } from '@/modules/procurement/components/document-comments'
import { AuditTimeline } from '@/shared/audit'
import { appRoutes } from '@/shared/constants/app-routes'
import { queryKeys } from '@/shared/constants/query-keys'
import { CUSTOMER_GROUP, CUSTOMER_GROUP_CODE, CUSTOMER_TYPE, CUSTOMER_TYPE_CODE } from '@/shared/constants/statuses'
import { getCrudRootKey } from '@/shared/crud'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { DeleteConfirmButton } from '@/shared/ui/delete-confirm-button'
import { DetailPageHeader } from '@/shared/ui/detail-page-header'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NotFoundPage } from '@/shared/ui/not-found-page'
import { NumberInput } from '@/shared/ui/number-input'
import { PageContainer } from '@/shared/ui/page-container'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { RequiredMark } from '@/shared/ui/required-mark'
import { SearchSelect } from '@/shared/ui/search-select'
import { SectionHeading } from '@/shared/ui/section-heading'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Skeleton } from '@/shared/ui/skeleton'
import { Switch } from '@/shared/ui/switch'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shared/ui/tabs'
import { Textarea } from '@/shared/ui/textarea'
import { formatMoney } from '@/shared/utils/format-money'
import { CUSTOMER_API, customerApi } from '../api/customer-api'
import { CustomerAddressesEditor } from '../components/customer-addresses-editor'
import { CustomerContactsEditor } from '../components/customer-contacts-editor'
import { CustomerOrdersTab } from '../components/customer-orders-tab'
import { useCustomer } from '../hooks/use-customers'
import { useSalesOrderPickOptions } from '../hooks/use-sales-orders'
import type { Customer, CustomerInput } from '../types/customer'
import { prepareCustomerInput, type CustomerFormTab } from '../utils/customer-form-rules'

type CustomerTab = CustomerFormTab | 'orders'

function toDraft(c?: Customer): CustomerInput {
  return {
    name: c?.name ?? '',
    short_name: c?.short_name ?? '',
    customer_type: c?.customer_type ?? CUSTOMER_TYPE_CODE.ORGANIZATION,
    customer_group: c?.customer_group ?? CUSTOMER_GROUP_CODE.AGENT,
    internal_company_id: c?.internal_company_id ?? 0,
    tax_code: c?.tax_code ?? '',
    address: c?.address ?? '',
    phone: c?.phone ?? '',
    email: c?.email ?? '',
    company_id: c?.company_id ?? 0,
    brand: c?.brand ?? '',
    credit_limit: c?.credit_limit ?? 0,
    payment_days: c?.payment_days ?? 0,
    note: c?.note ?? '',
    is_active: c?.is_active ?? true,
    contacts: c?.contacts ?? [],
    addresses: c?.addresses ?? [],
  }
}

/**
 * Trang khách hàng (kế hoạch 261207 P8): `/new` thêm khách, `/:id` xem và sửa (mở là sửa ngay khi có quyền — sổ `/ui`
 * UX-01). Một biểu mẫu chung cho hai đường; tab Thông tin · Liên hệ · Địa chỉ giao · Đơn hàng; cột phải Trao đổi + Lịch sử
 * (UX-02).
 */
export function CustomerPage() {
  const { id } = useParams()
  const customerId = Number(id ?? 0)
  const { data: customer, isLoading, isError } = useCustomer(customerId)
  if (id && isLoading) {
    return (
      <PageContainer>
        <Skeleton className="h-64 w-full" />
      </PageContainer>
    )
  }
  if (id && (isError || !customer)) return <NotFoundPage />
  return <CustomerEditor key={customer?.updated_at ?? 'new'} customer={customer} />
}

interface FieldProps {
  label: string
  htmlFor?: string
  required?: boolean
  children: ReactNode
  className?: string
}

function Field({ label, htmlFor, required, children, className }: FieldProps) {
  return (
    <div className={className ?? 'space-y-1.5'}>
      <Label htmlFor={htmlFor} className="flex items-center gap-1">
        {label} {required && <RequiredMark hint="Bắt buộc nhập trước khi lưu" />}
      </Label>
      {children}
    </div>
  )
}

function CustomerEditor({ customer }: { customer?: Customer }) {
  const navigate = useNavigate()
  const qc = useQueryClient()
  const { can } = usePermission()
  const editable = customer ? can('customer', 'write') : can('customer', 'create')
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  const [draft, setDraft] = useState<CustomerInput>(() => toDraft(customer))
  const [dirty, setDirty] = useState(false)
  const [tab, setTab] = useState<CustomerTab>('info')
  const { data: pick } = useSalesOrderPickOptions(editable && can('sales_order', 'read'))

  const patch = (value: Partial<CustomerInput>) => {
    setDraft((d) => ({ ...d, ...value }))
    setDirty(true)
  }
  const isInternal = draft.customer_group === CUSTOMER_GROUP_CODE.INTERNAL

  //  Công ty đang lưu luôn có trong ô chọn, kể cả khi người xem không đọc được danh sách công ty (thiếu quyền đơn hàng).
  const companyOptions = (pick?.companies ?? []).map((c) => ({ value: String(c.id), label: c.name, hint: c.code }))
  const withCurrent = (cid: number, name?: string) =>
    cid && !companyOptions.some((o) => o.value === String(cid))
      ? [{ value: String(cid), label: name || `Công ty #${cid}` }, ...companyOptions]
      : companyOptions

  const refresh = (saved: Customer) => {
    qc.setQueryData(queryKeys.crm.customer(saved.id), saved)
    void qc.invalidateQueries({ queryKey: getCrudRootKey(CUSTOMER_API) })
    //  Ô chọn khách trên đơn hàng mang liên hệ / địa chỉ mặc định của khách — làm mới cả nhánh CRM.
    void qc.invalidateQueries({ queryKey: queryKeys.crm.all })
  }

  const save = async () => {
    if (busyRef.current) return
    const check = prepareCustomerInput(draft)
    if (!check.ok) {
      setTab(check.tab)
      toast.error(check.message)
      return
    }
    busyRef.current = true
    setBusy(true)
    try {
      const saved = customer ? await customerApi.update(customer.id, check.body) : await customerApi.create(check.body)
      toast.success(customer ? 'Đã lưu khách hàng' : 'Đã thêm khách hàng')
      for (const w of saved.warnings ?? []) toast.warning(w)
      setDirty(false)
      refresh(saved)
      if (!customer) navigate(appRoutes.customer.customerDetail(saved.id), { replace: true })
    } catch {
      //  Câu lỗi của máy chủ (trùng mã số thuế, khách nội bộ thiếu công ty…) đã được lớp gọi API báo.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  const remove = async () => {
    if (!customer) return
    try {
      await customerApi.remove(customer.id)
    } catch {
      //  Khách đã có đơn (400) — lớp gọi API đã báo câu của máy chủ.
      return
    }
    toast.success('Đã xóa khách hàng')
    void qc.invalidateQueries({ queryKey: getCrudRootKey(CUSTOMER_API) })
    navigate(appRoutes.customer.customers, { replace: true })
  }

  const text = (key: 'name' | 'short_name' | 'tax_code' | 'phone' | 'email' | 'brand', max: number, placeholder?: string) =>
    editable ? (
      <Input
        id={`cus-${key}`}
        maxLength={max}
        value={draft[key]}
        placeholder={placeholder}
        onChange={(e) => patch({ [key]: e.target.value })}
      />
    ) : (
      <ReadOnlyValue>{customer?.[key]}</ReadOnlyValue>
    )

  const statusBadge = customer ? (
    customer.is_active ? <Badge variant="secondary">Đang dùng</Badge> : <Badge variant="outline">Ngưng dùng</Badge>
  ) : undefined

  return (
    <PageContainer>
      <DetailPageHeader
        backTo={appRoutes.customer.customers}
        backLabel="Danh sách khách hàng"
        title={customer ? `${customer.code} · ${customer.name}` : 'Thêm khách hàng'}
        badges={statusBadge}
        primaryActions={
          editable ? (
            <Button type="button" onClick={() => void save()} disabled={busy || (!!customer && !dirty)}>
              <Save />
              {customer ? 'Lưu' : 'Thêm khách hàng'}
            </Button>
          ) : undefined
        }
        secondaryActions={
          customer && can('customer', 'delete') ? (
            <DeleteConfirmButton
              recordName={`${customer.code} — ${customer.name}`}
              warning="Khách đã có đơn hàng thì không xóa được, chỉ ngưng dùng."
              onConfirm={remove}
            />
          ) : undefined
        }
      />

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-5">
          <Tabs value={tab} onValueChange={(v) => setTab(v as CustomerTab)}>
            <TabsList>
              <TabsTrigger value="info">Thông tin</TabsTrigger>
              <TabsTrigger value="contacts">Liên hệ ({draft.contacts.length})</TabsTrigger>
              <TabsTrigger value="addresses">Địa chỉ giao ({draft.addresses.length})</TabsTrigger>
              {customer && <TabsTrigger value="orders">Đơn hàng</TabsTrigger>}
            </TabsList>

            <TabsContent value="info" className="mt-4">
              <Card className="gap-4 p-5">
                <SectionHeading>Thông tin chung</SectionHeading>
                <div className="grid gap-4 md:grid-cols-2">
                  {customer && (
                    <Field label="Mã khách hàng">
                      <ReadOnlyValue>{customer.code}</ReadOnlyValue>
                    </Field>
                  )}
                  <Field label="Tên khách hàng" htmlFor="cus-name" required={editable} className="space-y-1.5 md:col-span-2">
                    {text('name', 255)}
                  </Field>
                  <Field label="Tên ngắn" htmlFor="cus-short_name">{text('short_name', 100)}</Field>
                  <Field label="Loại khách hàng">
                    {editable ? (
                      <Select value={String(draft.customer_type)} onValueChange={(v) => patch({ customer_type: Number(v) })}>
                        <SelectTrigger className="w-full" aria-label="Loại khách hàng">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          {CUSTOMER_TYPE.map((o) => (
                            <SelectItem key={o.value} value={o.value}>
                              {o.label}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    ) : (
                      <ReadOnlyValue>{customer?.customer_type_label}</ReadOnlyValue>
                    )}
                  </Field>
                  <Field label="Nhóm khách hàng">
                    {editable ? (
                      <Select value={String(draft.customer_group)} onValueChange={(v) => patch({ customer_group: Number(v) })}>
                        <SelectTrigger className="w-full" aria-label="Nhóm khách hàng">
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          {CUSTOMER_GROUP.map((o) => (
                            <SelectItem key={o.value} value={o.value}>
                              {o.label}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    ) : (
                      <ReadOnlyValue>{customer?.customer_group_label}</ReadOnlyValue>
                    )}
                  </Field>
                  {isInternal && (
                    <Field label="Công ty trong tập đoàn" htmlFor="cus-internal-company" required={editable}>
                      {editable ? (
                        <SearchSelect
                          id="cus-internal-company"
                          value={draft.internal_company_id ? String(draft.internal_company_id) : ''}
                          options={withCurrent(draft.internal_company_id, customer?.internal_company_name)}
                          placeholder="Chọn công ty…"
                          onChange={(v) => patch({ internal_company_id: v ? Number(v) : 0 })}
                        />
                      ) : (
                        <ReadOnlyValue>{customer?.internal_company_name}</ReadOnlyValue>
                      )}
                    </Field>
                  )}
                  <Field label="Mã số thuế" htmlFor="cus-tax_code">{text('tax_code', 30)}</Field>
                  <Field label="Điện thoại" htmlFor="cus-phone">{text('phone', 30)}</Field>
                  <Field label="Email" htmlFor="cus-email">{text('email', 255)}</Field>
                  <Field label="Thương hiệu phụ trách" htmlFor="cus-brand">{text('brand', 100)}</Field>
                  <Field label="Địa chỉ" htmlFor="cus-address" className="space-y-1.5 md:col-span-2">
                    {editable ? (
                      <Input id="cus-address" maxLength={500} value={draft.address} onChange={(e) => patch({ address: e.target.value })} />
                    ) : (
                      <ReadOnlyValue>{customer?.address}</ReadOnlyValue>
                    )}
                  </Field>
                </div>

                <SectionHeading className="mt-2">Kinh doanh và công nợ</SectionHeading>
                <div className="grid gap-4 md:grid-cols-2">
                  <Field label="Công ty phụ trách khách" htmlFor="cus-company">
                    {editable ? (
                      <SearchSelect
                        id="cus-company"
                        value={draft.company_id ? String(draft.company_id) : ''}
                        options={withCurrent(draft.company_id, customer?.company_name)}
                        placeholder="Mặc định theo hồ sơ người lập"
                        clearable
                        onChange={(v) => patch({ company_id: v ? Number(v) : 0 })}
                      />
                    ) : (
                      <ReadOnlyValue>{customer?.company_name}</ReadOnlyValue>
                    )}
                  </Field>
                  <Field label="Người phụ trách">
                    <ReadOnlyValue>{customer ? customer.owner_name : 'Người thêm khách'}</ReadOnlyValue>
                  </Field>
                  <Field label="Hạn mức nợ (0 = không giới hạn)" htmlFor="cus-credit-limit">
                    {editable ? (
                      <NumberInput
                        id="cus-credit-limit"
                        value={draft.credit_limit}
                        decimals={false}
                        onChange={(v) => patch({ credit_limit: v })}
                      />
                    ) : (
                      <ReadOnlyValue>{customer?.credit_limit ? formatMoney(customer.credit_limit) : 'Không giới hạn'}</ReadOnlyValue>
                    )}
                  </Field>
                  <Field label="Số ngày được nợ" htmlFor="cus-payment-days">
                    {editable ? (
                      <NumberInput
                        id="cus-payment-days"
                        value={draft.payment_days}
                        decimals={false}
                        max={3650}
                        onChange={(v) => patch({ payment_days: v })}
                      />
                    ) : (
                      <ReadOnlyValue>{String(customer?.payment_days ?? 0)}</ReadOnlyValue>
                    )}
                  </Field>
                  {customer?.department_name ? (
                    <Field label="Phòng ban">
                      <ReadOnlyValue>{customer.department_name}</ReadOnlyValue>
                    </Field>
                  ) : null}
                  <Field label="Đang dùng">
                    <div className="flex min-h-9 items-center gap-2">
                      <Switch
                        checked={draft.is_active}
                        disabled={!editable}
                        aria-label="Đang dùng"
                        onCheckedChange={(v) => patch({ is_active: v })}
                      />
                      <span className="text-sm text-muted-foreground">{draft.is_active ? 'Đang dùng' : 'Ngưng dùng'}</span>
                    </div>
                  </Field>
                  <Field label="Ghi chú" htmlFor="cus-note" className="space-y-1.5 md:col-span-2">
                    {editable ? (
                      <Textarea id="cus-note" maxLength={500} value={draft.note} onChange={(e) => patch({ note: e.target.value })} />
                    ) : (
                      <ReadOnlyValue multiline>{customer?.note}</ReadOnlyValue>
                    )}
                  </Field>
                </div>
              </Card>
            </TabsContent>

            <TabsContent value="contacts" className="mt-4">
              <CustomerContactsEditor rows={draft.contacts} onChange={editable ? (rows) => patch({ contacts: rows }) : undefined} />
            </TabsContent>

            <TabsContent value="addresses" className="mt-4">
              <CustomerAddressesEditor
                rows={draft.addresses}
                onChange={editable ? (rows) => patch({ addresses: rows }) : undefined}
              />
            </TabsContent>

            {customer && (
              <TabsContent value="orders" className="mt-4">
                <CustomerOrdersTab customerId={customer.id} />
              </TabsContent>
            )}
          </Tabs>
          {editable && dirty && customer && (
            <p className="text-xs text-muted-foreground">Có thay đổi chưa lưu — bấm Lưu ở đầu trang.</p>
          )}
        </div>

        {customer && (
          <div className="space-y-5">
            <DocumentComments entity="customer" entityId={customer.id} />
            <AuditTimeline entity="customer" entityId={customer.id} />
          </div>
        )}
      </div>
    </PageContainer>
  )
}
