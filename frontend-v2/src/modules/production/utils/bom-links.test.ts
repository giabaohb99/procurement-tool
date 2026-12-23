import { describe, expect, it } from 'vitest'

import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import { componentHref } from './bom-links'

const INTERMEDIATE = BOM_LINE_ROLE_CODE.INTERMEDIATE

describe('componentHref (duoc-CR-878)', () => {
  it('mã nào cũng mở được: ghim thì đúng bản, ruột thì tab Định mức, còn lại trang mã', () => {
    expect(componentHref({ component_id: 5, component_bom_id: 9, line_role: INTERMEDIATE })).toBe('/production/products/5?tab=bom&bom=9')
    expect(componentHref({ component_id: 5, component_bom_id: null, line_role: INTERMEDIATE })).toBe('/production/products/5?tab=bom')
    expect(componentHref({ component_id: 5, component_bom_id: null, line_role: 1 })).toBe('/production/products/5')
  })

  it('dòng chưa gắn mã thì không có liên kết', () => {
    expect(componentHref({ component_id: null, component_bom_id: null, line_role: 1 })).toBeNull()
  })
})
