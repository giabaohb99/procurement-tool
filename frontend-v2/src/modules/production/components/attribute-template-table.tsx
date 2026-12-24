import { ChevronRight } from 'lucide-react'
import { useMemo, type ComponentProps } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { DataTable } from '@/shared/data-table'
import { matchesVietnamese } from '@/shared/utils/vn-text'
import { ATTRIBUTE_TEMPLATE_COLUMNS, type AttributeTemplateRow } from '../config/attribute-template-columns'
import { useAttributeTemplates } from '../hooks/use-attribute-templates'
import { useAttributeUnits } from '../hooks/use-attributes'
import type { Attribute } from '../types/attribute'
import { getTemplateSummary } from '../utils/attribute-template'

type TableProps = ComponentProps<typeof DataTable<AttributeTemplateRow>>

interface AttributeTemplateTableProps extends Pick<TableProps, 'toolbar' | 'mobileToolbar' | 'keepFilterParams'> {
  attributes: Attribute[] | undefined
  keyword: string
  paginate: (rows: AttributeTemplateRow[] | undefined) => Pick<TableProps, 'rows' | 'pagination'>
}

/** Cách xem *Mẫu có sẵn* của màn Thuộc tính sản phẩm (duoc-CR-894): bấm một mẫu là mở trang sửa. */
export function AttributeTemplateTable({ attributes, keyword, paginate, ...toolbars }: AttributeTemplateTableProps) {
  const canWrite = usePermission().can('product', 'write')
  const list = useAttributeTemplates()
  const { data: units } = useAttributeUnits()
  const navigate = useNavigate()
  const rows = useMemo(
    () => (list.data && attributes ? list.data.map((t) => ({ ...t, summary: getTemplateSummary(t, attributes, units ?? []) })).filter((t) => matchesVietnamese([t.name, t.item_group, t.summary], keyword)) : undefined),
    [list.data, attributes, units, keyword],
  )
  return (
    <DataTable
      {...toolbars}
      columns={ATTRIBUTE_TEMPLATE_COLUMNS}
      {...paginate(rows)}
      idColumn={false}
      getRowId={(t) => t.id}
      getRowHref={canWrite ? (t) => appRoutes.production.attributeTemplateDetail(t.id) : undefined}
      onRowClick={canWrite ? (t) => navigate(appRoutes.production.attributeTemplateDetail(t.id)) : undefined}
      isLoading={rows === undefined && !list.isError}
      isError={list.isError}
      onRefresh={list.refetch}
      emptyMessage={keyword.trim() ? `Không có mẫu nào khớp "${keyword.trim()}".` : 'Chưa có mẫu nào. Bấm Thêm mẫu để tạo mẫu đầu tiên.'}
      storageKey="production.attribute-templates"
      mobileCard={(t) => (
        <div className="flex items-center gap-3">
          <div className="min-w-0 flex-1 space-y-1">
            <p className="text-[15px] leading-snug font-semibold break-words">{t.name}</p>
            <p className="text-sm text-muted-foreground">{t.summary}</p>
            {t.item_group && <p className="text-xs text-muted-foreground">{t.item_group}</p>}
          </div>
          {canWrite && <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />}
        </div>
      )}
    />
  )
}
