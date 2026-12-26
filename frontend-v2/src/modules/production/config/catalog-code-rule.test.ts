import { describe, expect, it } from 'vitest'

import { PLAIN_CODE_RULE, resolveFormFields } from '@/shared/crud'
import { ITEM_GROUP_CRUD_CONFIG } from './item-group-crud'
import { PRODUCT_BRAND_CRUD_CONFIG } from './product-brand-crud'
import { UNIT_CRUD_CONFIG } from './unit-crud'

describe('catalog code fields of Production (bao-CR-810)', () => {
  it('unit and item group forms check new codes as letters and digits written together, locked after create', () => {
    for (const config of [UNIT_CRUD_CONFIG, ITEM_GROUP_CRUD_CONFIG, PRODUCT_BRAND_CRUD_CONFIG]) {
      const code = resolveFormFields(config.formFields, {}).find((f) => f.name === 'code')
      expect(code?.pattern).toBe(PLAIN_CODE_RULE)
      //  Khóa lúc sửa: mã cũ có gạch không bị luật mới chặn nút Lưu, và backend vốn không cho đổi mã.
      expect(code?.readonlyOnEdit).toBe(true)
    }
  })
})
