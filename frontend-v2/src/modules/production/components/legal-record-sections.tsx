import { Pencil } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import type { LegalParty, LegalScope } from '../types/legal'
import { nameOrId } from '../utils/legal-display'
import { scopeLabel } from '../utils/legal-scope-row'

function SectionTitle({ title, onEdit, editLabel }: { title: string; onEdit?: () => void; editLabel: string }) {
  return (
    <div className="flex items-center justify-between gap-2">
      <h4 className="text-sm font-semibold">{title}</h4>
      {onEdit && (
        <Button type="button" variant="ghost" size="sm" onClick={onEdit}>
          <Pencil className="size-3.5" />
          {editLabel}
        </Button>
      )}
    </div>
  )
}

/** Khối *Các bên* của hồ sơ: vai, tên (tên công ty / nơi gia công lấy từ BE-9, thiếu thì `#id`). `onEdit` có khi người xem có `legal_name.write`. */
export function LegalPartiesSection({ parties, onEdit }: { parties: LegalParty[]; onEdit?: () => void }) {
  return (
    <section className="space-y-1.5">
      <SectionTitle title="Các bên" editLabel="Sửa các bên" onEdit={onEdit} />
      {parties.length === 0 ? (
        <p className="text-sm text-muted-foreground">Chưa ghi bên nào.</p>
      ) : (
        <ul className="space-y-1 text-sm">
          {parties.map((p) => {
            const linked = nameOrId(p.company_name, p.company_id) || nameOrId(p.supplier_name, p.supplier_id)
            return (
              <li key={p.id} className="break-words">
                <span className="text-muted-foreground">{p.party_role_label}: </span>
                <span className="font-medium">{p.party_name || linked}</span>
                {p.party_name && linked && p.party_name !== linked && <span className="text-muted-foreground"> ({linked})</span>}
                {p.note && <span className="text-muted-foreground"> · {p.note}</span>}
              </li>
            )
          })}
        </ul>
      )}
    </section>
  )
}

/** Khối *Phạm vi áp dụng*: phạm vi rỗng nghĩa là *Không giới hạn* (hồ sơ áp dụng cho mọi mã mang tên này). */
export function LegalScopesSection({ scopes, onEdit }: { scopes: LegalScope[]; onEdit?: () => void }) {
  return (
    <section className="space-y-1.5">
      <SectionTitle title="Phạm vi áp dụng" editLabel="Sửa phạm vi" onEdit={onEdit} />
      {scopes.length === 0 ? (
        <p className="text-sm text-muted-foreground">Không giới hạn</p>
      ) : (
        <ul className="space-y-1 text-sm">
          {scopes.map((s) => {
            const kind = s.brand_id ? 'Thương hiệu' : s.company_id ? 'Công ty' : s.supplier_id ? 'Nơi gia công' : s.product_id ? 'Mã' : ''
            return (
              <li key={s.id} className="break-words">
                <span className="text-muted-foreground">{kind}: </span>
                <span className="font-medium">{scopeLabel(s)}</span>
                {s.supplier_id && s.relation_type > 0 && <span className="text-muted-foreground"> ({s.relation_type_label})</span>}
                {s.note && <span className="text-muted-foreground"> · {s.note}</span>}
              </li>
            )
          })}
        </ul>
      )}
    </section>
  )
}
