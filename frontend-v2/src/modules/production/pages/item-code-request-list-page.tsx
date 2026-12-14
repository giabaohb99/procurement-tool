import { CrudListPage } from '@/shared/crud'
import { ITEM_CODE_REQUEST_CRUD_CONFIG } from '../config/item-code-request-crud'

export function ItemCodeRequestListPage() {
  return <CrudListPage config={ITEM_CODE_REQUEST_CRUD_CONFIG} />
}
