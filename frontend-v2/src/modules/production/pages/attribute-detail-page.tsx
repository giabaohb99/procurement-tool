import { CrudDetailPage } from '@/shared/crud'
import { ATTRIBUTE_CRUD_CONFIG } from '../config/attribute-crud'

export function AttributeDetailPage() {
  return <CrudDetailPage config={ATTRIBUTE_CRUD_CONFIG} />
}
