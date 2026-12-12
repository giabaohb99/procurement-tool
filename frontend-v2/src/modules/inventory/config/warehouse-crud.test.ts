import { describe, expect, it } from 'vitest'

import { PLAIN_CODE_RULE, resolveFormFields } from '@/shared/crud'
import { WAREHOUSE_CRUD_CONFIG } from './warehouse-crud'

describe('warehouse code field (bao-CR-810)', () => {
  it('checks a new warehouse code as letters and digits written together, locked after create', () => {
    const code = resolveFormFields(WAREHOUSE_CRUD_CONFIG.formFields, {}).find((f) => f.name === 'code')
    expect(code?.pattern).toBe(PLAIN_CODE_RULE)
    expect(code?.required).toBe(true)
    expect(code?.readonlyOnEdit).toBe(true)
  })
})
