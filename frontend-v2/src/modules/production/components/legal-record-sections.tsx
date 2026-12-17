import { ExternalLink, Pencil } from 'lucide-react'
import type { ReactNode } from 'react'

import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import type { LegalParty, LegalRecord, LegalScope } from '../types/legal'
import { nameOrId } from '../utils/legal-display'
import { SCOPE_KIND_LABEL, scopeLabel, type ScopeKind } from '../utils/legal-scope-row'
import { LegalBlank } from './legal-state-badge'

/** Đầu một mục con của thẻ hồ sơ: tiêu đề bên trái, nút sửa nhỏ kiểu ghost ngay cạnh (có khi người xem có `legal_name.write`). */
function SectionTitle({ title, onEdit, editLabel }: { title: string; onEdit?: () => void; editLabel?: string }) {
  return (
    <div className="flex min-h-7 items-center justify-between gap-2">
      <h4 className="text-sm font-semibold">{title}</h4>
      {onEdit && (
        <Button type="button" variant="ghost" size="sm" className="h-7 gap-1 px-2 text-xs text-muted-foreground" onClick={onEdit}>
          <Pencil className="size-3" />
          {editLabel}
        </Button>
      )}
    </div>
  )
}

function InfoRow({ label, children }: { label: string; children: ReactNode }) {
  return (
    <>
      <dt className="text-muted-foreground">{label}</dt>
      <dd className="min-w-0 break-words">{children || <LegalBlank />}</dd>
    </>
  )
}

/**
 * Khối *Thông tin* của hồ sơ: danh sách nhãn, giá trị (nhãn một cột bề rộng cố định nên giá trị thẳng hàng). Ô trống hiện gạch mờ.
 * Đường dẫn chỉ thành liên kết khi là `http(s)://`; chuỗi khác (dữ liệu cũ, `javascript:`) hiện chữ trơn.
 */
export function LegalRecordInfoSection({ record, invoiceCompany }: { record: LegalRecord; invoiceCompany: string }) {
  return (
    <section className="space-y-1.5">
      <SectionTitle title="Thông tin" />
      <dl className="grid grid-cols-[9.5rem_minmax(0,1fr)] gap-x-3 gap-y-2 text-sm">
        <InfoRow label="Cách có hàng">{record.supply_mode_label}</InfoRow>
        <InfoRow label="Công ty nhận hóa đơn">{invoiceCompany}</InfoRow>
        <InfoRow label="Thư mục hồ sơ gốc">
          {/^https?:\/\//i.test(record.document_url) ? (
            <a href={record.document_url} target="_blank" rel="noopener noreferrer" title={record.document_url} className="inline-flex items-center gap-1 text-primary hover:underline">
              Mở liên kết <ExternalLink className="size-3" />
            </a>
          ) : (
            record.document_url
          )}
        </InfoRow>
        <InfoRow label="Ghi chú">{record.note}</InfoRow>
      </dl>
    </section>
  )
}

/** Gom các bên theo vai, giữ thứ tự vai xuất hiện lần đầu (máy chủ đã xếp sẵn). */
function groupPartiesByRole(parties: LegalParty[]): Array<{ role: number; label: string; items: LegalParty[] }> {
  const groups: Array<{ role: number; label: string; items: LegalParty[] }> = []
  for (const p of parties) {
    const found = groups.find((g) => g.role === p.party_role)
    if (found) found.items.push(p)
    else groups.push({ role: p.party_role, label: p.party_role_label, items: [p] })
  }
  return groups
}

/**
 * Khối *Các bên* của hồ sơ: vai là chú thích mờ ở cột trái bề rộng cố định, tên các bên cùng vai xếp dọc bên phải
 * (tên công ty / nơi gia công lấy từ BE-9, thiếu thì `#id`). `onEdit` có khi người xem có `legal_name.write`.
 */
export function LegalPartiesSection({ parties, onEdit }: { parties: LegalParty[]; onEdit?: () => void }) {
  return (
    <section className="space-y-1.5">
      <SectionTitle title="Các bên" editLabel="Sửa các bên" onEdit={onEdit} />
      {parties.length === 0 ? (
        <p className="text-sm text-muted-foreground">Chưa ghi bên nào.</p>
      ) : (
        <dl className="grid grid-cols-[9.5rem_minmax(0,1fr)] gap-x-3 gap-y-2 text-sm">
          {groupPartiesByRole(parties).map((g) => (
            <div key={g.role} className="contents">
              <dt className="text-muted-foreground">{g.label}</dt>
              {/*  Nhiều bên cùng vai thì có chấm đầu dòng: không có chấm, bên thứ hai tên ngắn đọc ra như phần xuống dòng của bên thứ nhất. */}
              <dd className={cn('min-w-0 space-y-1', g.items.length > 1 && 'list-disc pl-4 marker:text-muted-foreground/60')}>
                {g.items.map((p) => {
                  const linked = nameOrId(p.company_name, p.company_id) || nameOrId(p.supplier_name, p.supplier_id)
                  return (
                    <div key={p.id} className={cn('break-words', g.items.length > 1 && 'list-item')}>
                      <span className="font-medium">{p.party_name || linked}</span>
                      {p.party_name && linked && p.party_name !== linked && <span className="text-muted-foreground"> ({linked})</span>}
                      {p.note && <span className="text-muted-foreground"> · {p.note}</span>}
                    </div>
                  )
                })}
              </dd>
            </div>
          ))}
        </dl>
      )}
    </section>
  )
}

const scopeKind = (s: LegalScope): ScopeKind | '' => (s.brand_id ? 'brand' : s.company_id ? 'company' : s.supplier_id ? 'supplier' : s.product_id ? 'product' : '')
const CHIP = 'inline-flex max-w-full flex-wrap items-baseline gap-x-1.5 rounded-md border bg-muted/40 px-2 py-1 text-sm'

/** Khối *Phạm vi áp dụng*: mỗi phạm vi một chip; phạm vi rỗng nghĩa là *Không giới hạn* (hồ sơ áp dụng cho mọi mã mang tên này). */
export function LegalScopesSection({ scopes, onEdit }: { scopes: LegalScope[]; onEdit?: () => void }) {
  return (
    <section className="space-y-1.5">
      <SectionTitle title="Phạm vi áp dụng" editLabel="Sửa phạm vi" onEdit={onEdit} />
      <ul className="flex flex-wrap gap-1.5">
        {scopes.length === 0 && (
          <li className={CHIP}>
            <span className="text-muted-foreground">Không giới hạn</span>
          </li>
        )}
        {scopes.map((s) => {
          const kind = scopeKind(s)
          return (
            <li key={s.id} className={CHIP}>
              {kind && <span className="text-xs text-muted-foreground">{SCOPE_KIND_LABEL[kind]}</span>}
              <span className="min-w-0 break-words font-medium">{scopeLabel(s)}</span>
              {s.supplier_id && s.relation_type > 0 && <span className="text-xs text-muted-foreground">({s.relation_type_label})</span>}
              {s.note && <span className="text-xs text-muted-foreground">· {s.note}</span>}
            </li>
          )
        })}
      </ul>
    </section>
  )
}
