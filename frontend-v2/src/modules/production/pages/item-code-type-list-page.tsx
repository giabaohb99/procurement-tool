import { CrudListPage } from '@/shared/crud'
import { ITEM_CODE_TYPE_CRUD_CONFIG } from '../config/item-code-type-crud'

export function ItemCodeTypeListPage() {
  return <CrudListPage config={ITEM_CODE_TYPE_CRUD_CONFIG} />
}
