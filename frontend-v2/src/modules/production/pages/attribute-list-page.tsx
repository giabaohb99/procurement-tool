import { CrudListPage } from '@/shared/crud'
import { ATTRIBUTE_CRUD_CONFIG } from '../config/attribute-crud'

export function AttributeListPage() {
  return <CrudListPage config={ATTRIBUTE_CRUD_CONFIG} />
}
