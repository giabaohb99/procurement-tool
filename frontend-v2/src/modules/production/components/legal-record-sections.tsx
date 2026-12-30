import { ExternalLink, Pencil } from 'lucide-react'
import type { ReactNode } from 'react'

import { LEGAL_OWNERSHIP_CODE, LEGAL_SUPPLY_MODE_CODE } from '@/shared/constants/statuses'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import type { LegalRecord, LegalScope } from '../types/legal'
import { nameOrId } from '../utils/legal-display'
import { groupLegalParties } from '../utils/legal-party-groups'
import { HIDDEN_PROCESSOR_SCOPE } from '../utils/legal-record-summary'
import { SCOPE_KIND_LABEL, scopeLabel, type ScopeKind } from '../utils/legal-scope-row'

/** Mỗi cột MỘT nội dung (duoc-CR-912): quyền dùng tên, phạm vi sử dụng, nguồn hàng và hóa đơn. Nút sửa nhỏ ngay cạnh. */
function RecordSection({ title, onEdit, editLabel, children }: { title: string; onEdit?: () => void; editLabel: string; children: ReactNode }) {
  return (
    <section className="min-w-0 space-y-3 p-4 max-md:p-3">
      <div className="flex min-h-7 items-center justify-between gap-2">
        <h4 className="text-sm font-semibold">{title}</h4>
        {onEdit && (
          <Button type="button" variant="ghost" size="sm" aria-label={editLabel} title={editLabel} className="-mr-2 h-7 gap-1 px-2 text-xs text-primary hover:text-primary" onClick={onEdit}>
            <Pencil className="size-3" />
            Sửa
          </Button>
        )}
      </div>
      {children}
    </section>
  )
}

/** Một dòng: nhãn mờ ở trên, giá trị ở dưới (cột hẹp nên không xếp ngang), kèm câu giải nghĩa khi giá trị là chữ chuyên môn. */
function InfoRow({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return (
    <div className="min-w-0 text-sm">
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="mt-0.5 font-medium break-words">{children}</dd>
      {hint && <dd className="text-xs text-muted-foreground">{hint}</dd>}
    </div>
  )
}

/** Ô chưa có gì gom về một câu cuối cột, thay cho mỗi ô một dòng gạch. */
function MissingLine({ children }: { children: ReactNode }) {
  return <p className="text-xs text-muted-foreground">{children}</p>
}

const SUPPLY_HINT: Record<number, string> = {
  [LEGAL_SUPPLY_MODE_CODE.SELF_MADE]: 'Mình lập định mức, đưa vật tư cho nơi gia công làm.',
  [LEGAL_SUPPLY_MODE_CODE.BOUGHT_FINISHED]: 'Mua trọn gói, nơi gia công lo nguyên liệu và bao bì.',
}

/** Cột *Nguồn hàng, hóa đơn*: nguồn hàng, công ty nhận hóa đơn, thư mục hồ sơ gốc. Đường dẫn chỉ thành liên kết khi là `http(s)://`; chuỗi khác (dữ liệu cũ, `javascript:`) hiện chữ trơn. */
export function LegalRecordInfoSection({ record, invoiceCompany, onEdit }: { record: LegalRecord; invoiceCompany: string; onEdit?: () => void }) {
  const hasSupply = record.supply_mode !== LEGAL_SUPPLY_MODE_CODE.UNSET
  const missing = [!hasSupply && 'nguồn hàng', !invoiceCompany && 'công ty nhận hóa đơn', !record.document_url && 'thư mục hồ sơ gốc'].filter(Boolean)
  return (
    <RecordSection title="Nguồn hàng, hóa đơn" editLabel="Sửa hồ sơ" onEdit={onEdit}>
      <dl className="space-y-3 empty:hidden">
        {hasSupply && <InfoRow label="Nguồn hàng" hint={SUPPLY_HINT[record.supply_mode]}>{record.supply_mode_label}</InfoRow>}
        {invoiceCompany && <InfoRow label="Công ty nhận hóa đơn">{invoiceCompany}</InfoRow>}
        {record.document_url && (
          <InfoRow label="Thư mục hồ sơ gốc">
            {/^https?:\/\//i.test(record.document_url) ? (
              <a href={record.document_url} target="_blank" rel="noopener noreferrer" title={record.document_url} className="inline-flex items-center gap-1 text-primary hover:underline">
                Mở thư mục <ExternalLink className="size-3" />
              </a>
            ) : (
              record.document_url
            )}
          </InfoRow>
        )}
      </dl>
      {missing.length > 0 && <MissingLine>Chưa ghi: {missing.join(', ')}.</MissingLine>}
    </RecordSection>
  )
}

const OWNERSHIP_HINT: Record<number, string> = {
  [LEGAL_OWNERSHIP_CODE.OWNED]: 'Tên của công ty mình.',
  [LEGAL_OWNERSHIP_CODE.EXCLUSIVE_NAME_RENT]: 'Tên của công ty khác, chỉ cho mình thuê.',
  [LEGAL_OWNERSHIP_CODE.MASS_NAME_RENT]: 'Tên của công ty khác, cho nhiều bên cùng thuê.',
  [LEGAL_OWNERSHIP_CODE.EXCLUSIVE_DISTRIBUTION]: 'Tên của công ty khác, chỉ mình được bán.',
  [LEGAL_OWNERSHIP_CODE.BOUGHT_FINISHED]: 'Tên của bên bán, mình mua hàng về bán lại.',
  [LEGAL_OWNERSHIP_CODE.CLIENT_AUTHORIZED]: 'Tên của khách, khách cho mình dùng.',
  [LEGAL_OWNERSHIP_CODE.CLIENT_AUTHORIZED_RENEWING]: 'Tên của khách, khách cho mình dùng.',
}

/** Cột *Quyền dùng tên pháp lý*: hình thức sở hữu, rồi các bên gom theo vai (tên công ty / nơi gia công lấy từ BE-9, thiếu thì `#id`). `onEdit` có khi người xem có `legal_name.write`. */
export function LegalPartiesSection({ record, onEdit }: { record: LegalRecord; onEdit?: () => void }) {
  const { parties } = record
  return (
    <RecordSection title="Quyền dùng tên pháp lý" editLabel="Sửa các bên" onEdit={onEdit}>
      <dl className="space-y-3 empty:hidden">
        {record.ownership_type !== LEGAL_OWNERSHIP_CODE.UNSET && <InfoRow label="Hình thức" hint={OWNERSHIP_HINT[record.ownership_type]}>{record.ownership_type_label}</InfoRow>}
        {groupLegalParties(parties).map((g) => (
          <InfoRow key={g.key} label={g.label}>
            {/*  Nhiều bên cùng vai thì có chấm đầu dòng: không có chấm, bên thứ hai tên ngắn đọc ra như phần xuống dòng của bên thứ nhất. */}
            <ul className={cn('space-y-1', g.items.length > 1 && 'list-disc pl-4 marker:text-muted-foreground/60')}>
              {g.items.map((p) => {
                const linked = nameOrId(p.company_name, p.company_id) || nameOrId(p.supplier_name, p.supplier_id)
                return (
                  <li key={p.id} className="break-words">
                    <span>{p.party_name || linked}</span>
                    {p.party_name && linked && p.party_name !== linked && <span className="font-normal text-muted-foreground"> ({linked})</span>}
                    {p.note && <span className="font-normal text-muted-foreground"> · {p.note}</span>}
                  </li>
                )
              })}
            </ul>
          </InfoRow>
        ))}
      </dl>
      {parties.length === 0 && <MissingLine>Chưa ghi ai đứng tên, ai được dùng tên.</MissingLine>}
    </RecordSection>
  )
}

const scopeKind = (s: LegalScope): ScopeKind | '' => (s.brand_id ? 'brand' : s.company_id ? 'company' : s.supplier_id ? 'supplier' : s.product_id ? 'product' : '')

/** Cột *Phạm vi sử dụng*: chưa ghi dòng nào nghĩa là dùng cho mọi mã mang tên này; có dòng thì gom theo loại (thương hiệu, công ty, nơi gia công, mã). */
export function LegalScopesSection({ scopes, processorsHidden = false, onEdit }: { scopes: LegalScope[]; processorsHidden?: boolean; onEdit?: () => void }) {
  const kinds = [...new Set(scopes.map(scopeKind))]
  return (
    <RecordSection title="Phạm vi sử dụng" editLabel="Sửa phạm vi" onEdit={onEdit}>
      {scopes.length === 0 && !processorsHidden ? (
        <div className="text-sm">
          <p className="font-medium">Mọi mã mang tên này</p>
          <p className="mt-0.5 text-xs text-muted-foreground">Không bó buộc thương hiệu, công ty, nơi gia công hay mã nào.</p>
        </div>
      ) : (
        <dl className="space-y-3">
          {kinds.map((kind) => (
            <InfoRow key={kind} label={`Chỉ ${kind ? SCOPE_KIND_LABEL[kind].toLowerCase() : 'đối tượng'}`}>
              <ul className="space-y-1">
                {scopes.filter((s) => scopeKind(s) === kind).map((s) => (
                  <li key={s.id} className="break-words">
                    <span>{scopeLabel(s)}</span>
                    {s.supplier_id && s.relation_type > 0 && <span className="font-normal text-muted-foreground"> ({s.relation_type_label})</span>}
                    {s.note && <span className="font-normal text-muted-foreground"> · {s.note}</span>}
                  </li>
                ))}
              </ul>
            </InfoRow>
          ))}
          {processorsHidden && <p className="text-xs text-muted-foreground">{HIDDEN_PROCESSOR_SCOPE}</p>}
        </dl>
      )}
    </RecordSection>
  )
}
