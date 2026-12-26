import { ArrowLeft, ArrowLeftRight } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Label } from '@/shared/ui/label'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { BomCompareTable } from '../components/bom-compare-table'
import { BomStatusBadge } from '../components/bom-status-badge'
import { useBomCompare } from '../hooks/use-bom-compare'
import { CHANGED_FIELDS, CHANGED_FIELD_LABEL, type BomDiff } from '../utils/bom-diff'
import { summaryText } from '../utils/bom-compare-display'
import type { BomDetail } from '../types/bom'

const toId = (raw: string | null): number => (raw !== null && /^\d+$/.test(raw) ? Number(raw) : 0)

function Side({ title, bom }: { title: string; bom: BomDetail }) {
  return (
    <div className="min-w-0 flex-1 rounded-lg border bg-card p-3 max-md:p-2.5">
      <p className="text-xs text-muted-foreground">{title}</p>
      <Link to={appRoutes.production.bomDetail(bom.id)} className="break-all font-mono text-sm font-semibold text-primary hover:underline">{bom.code}</Link>
      <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
        <span>Bản {bom.version_no}</span>
        <BomStatusBadge status={bom.status} label={bom.status_label} />
        <span className="min-w-0 break-words">{bom.product_code} · {bom.product_name}</span>
      </div>
    </div>
  )
}

function Summary({ diff }: { diff: BomDiff }) {
  const parts = CHANGED_FIELDS.filter((f) => diff.summary.byField[f] > 0)
  return (
    <div className="space-y-1.5 rounded-lg border bg-card p-3 text-sm max-md:p-2.5" role="status">
      <p className="font-medium">{summaryText(diff.summary)}</p>
      {parts.length > 0 && (
        <p className="text-xs text-muted-foreground">
          Ô đã đổi: {parts.map((f) => `${CHANGED_FIELD_LABEL[f].toLowerCase()} (${diff.summary.byField[f]})`).join(', ')}
        </p>
      )}
      {diff.header.length > 0 && (
        <ul className="space-y-0.5 border-t pt-1.5 text-xs">
          {diff.header.map((h) => (
            <li key={h.field}>
              <span className="text-muted-foreground">{h.label}: </span>
              <span className="line-through">{h.before || '—'}</span> → <span className="font-semibold">{h.after || '—'}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

/**
 * So hai bản định mức (duoc-CR-824, đợt 2b, B08): `?a=<bản cũ>&b=<bản mới>`. Hai lượt `GET /api/boms/{id}` (cùng quyền `bom.read`, mỗi lượt ghi
 * dấu *xem công thức* và đo thời lượng như mở bản thường). Cổng quyền là mục menu *Định mức* (gác tiền tố `/production/boms`).
 */
export function BomComparePage() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const { can } = usePermission()
  const aId = toId(params.get('a'))
  const bId = toId(params.get('b'))
  const valid = aId > 0 && bId > 0 && aId !== bId
  const { a, b, diff, isLoading, isError, refetch } = useBomCompare(valid ? aId : 0, valid ? bId : 0)
  const [hideSame, setHideSame] = useState(false)
  const rows = useMemo(() => (diff ? (hideSame ? diff.rows.filter((r) => r.kind !== 'same') : diff.rows) : []), [diff, hideSame])

  const sameProduct = a?.product_id === b?.product_id

  let body
  if (!valid) body = <p className="py-6 text-center text-sm text-muted-foreground">Chọn hai bản khác nhau ở màn Định mức rồi bấm So hai bản.</p>
  else if (!can('bom', 'read')) body = <p className="py-6 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem định mức.</p>
  else if (isLoading) body = <p className="py-6 text-center text-sm text-muted-foreground">Đang tải hai bản định mức…</p>
  else if (isError || !a || !b || !diff) {
    body = (
      <p className="py-6 text-center text-sm text-destructive">
        Không tải được một trong hai bản.{' '}
        <Button type="button" variant="link" size="sm" onClick={refetch}>Thử lại</Button>
      </p>
    )
  } else {
    body = (
      <div className="space-y-3">
        <div className="flex flex-col gap-2 md:flex-row md:items-stretch">
          <Side title={sameProduct ? 'Bản cũ' : 'Bản thứ nhất'} bom={a} />
          <Side title={sameProduct ? 'Bản mới' : 'Bản thứ hai'} bom={b} />
        </div>
        {!sameProduct && (
          <p role="note" className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm">
            Hai bản này của hai mã sản phẩm khác nhau, nên dòng thêm và dòng bỏ là khác nhau giữa hai mã, không phải thay đổi theo thời gian.
          </p>
        )}
        <div className="flex flex-wrap items-center gap-3">
          <Button type="button" size="sm" variant="outline" onClick={() => void navigate(appRoutes.production.bomCompareOf(bId, aId), { replace: true })}>
            <ArrowLeftRight className="size-4" /> Đổi chiều
          </Button>
          <Label className="flex items-center gap-2 font-normal">
            <Checkbox checked={hideSame} onCheckedChange={(v) => setHideSame(v === true)} /> Ẩn dòng giống
          </Label>
        </div>
        <Summary diff={diff} />
        <BomCompareTable rows={rows} />
      </div>
    )
  }

  return (
    <PageContainer>
      <PageHeader
        leading={<Link to={appRoutes.production.boms} aria-label="Về danh sách định mức" className="rounded-md p-1 text-muted-foreground hover:bg-muted"><ArrowLeft className="size-5" /></Link>}
        title="So hai bản định mức"
        description="Dòng nào thêm, dòng nào bỏ, ô nào đổi giữa bản cũ và bản mới, để soát trước khi duyệt."
      />
      {body}
    </PageContainer>
  )
}
