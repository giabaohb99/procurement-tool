import { useState } from 'react'
import { useParams, useSearchParams } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { ErrorState } from '@/shared/ui/error-state'
import { PageContainer } from '@/shared/ui/page-container'
import { Skeleton } from '@/shared/ui/skeleton'
import type { AttributeTemplate } from '../api/attribute-template-api'
import { AttributeTemplateForm, type TemplateDraft } from '../components/attribute-template-form'
import { useAttributeTemplates } from '../hooks/use-attribute-templates'
import { useAttributes } from '../hooks/use-attributes'
import type { Attribute } from '../types/attribute'
import { MAX_TEMPLATE_NAME } from '../utils/attribute-template'

const EMPTY_TEMPLATE: TemplateDraft = { name: '', item_role: 0, item_group: '', items: [] }

function buildCopy({ name, item_role, item_group, items }: AttributeTemplate): TemplateDraft {
  return { name: `${name.slice(0, MAX_TEMPLATE_NAME - 10)} (bản sao)`, item_role, item_group, items }
}

/** Trang một mẫu thuộc tính (duoc-CR-894): `/templates/new`, `/templates/new?from=<id>` là nhân bản, `/templates/:id` là sửa. */
export function AttributeTemplatePage() {
  const id = Number(useParams().id) || 0
  const [params] = useSearchParams()
  const sourceId = id || Number(params.get('from')) || 0
  const canWrite = usePermission().can('product', 'write')
  const templates = useAttributeTemplates(canWrite)
  const attributes = useAttributes({}, canWrite)

  if (!canWrite) return <ErrorState title="Bạn chưa có quyền sửa mẫu" description="Cần quyền sửa sản phẩm." />
  if (templates.isLoading || attributes.isLoading) return <PageContainer><Skeleton className="h-80 w-full" /></PageContainer>
  if (!templates.data || !attributes.data) return <ErrorState title="Chưa tải được mẫu" description="Hãy tải lại trang." />
  return (
    <PageContainer>
      <LoadedTemplate key={`${id}-${sourceId}`} isEditing={id > 0} sourceId={sourceId} templates={templates.data} attributes={attributes.data} />
    </PageContainer>
  )
}

interface LoadedTemplateProps {
  isEditing: boolean
  sourceId: number
  templates: AttributeTemplate[]
  attributes: Attribute[]
}

/** Giữ bản mẫu lúc MỞ trang: danh sách nạp lại (hay mẫu vừa bị xóa) không làm mất biểu mẫu đang mở. */
function LoadedTemplate({ isEditing, sourceId, templates, attributes }: LoadedTemplateProps) {
  const [source] = useState(() => templates.find((t) => t.id === sourceId))
  if (sourceId === 0 && !isEditing) return <AttributeTemplateForm template={EMPTY_TEMPLATE} attributes={attributes} />
  if (!source) return <ErrorState title="Không tìm thấy mẫu" description="Mẫu có thể đã bị xóa." />
  //  Mẫu của người khác thì chỉ nhân bản được, nên mở thẳng bản sao.
  return <AttributeTemplateForm template={isEditing && source.can_manage ? source : buildCopy(source)} attributes={attributes} />
}
