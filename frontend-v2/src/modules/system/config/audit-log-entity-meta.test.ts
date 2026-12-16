import { describe, expect, it } from 'vitest'

import { appRoutes } from '@/shared/constants/app-routes'
import { ENTITY_LABELS, ENTITY_ROUTES } from './audit-log-entity-meta'
import { AUDIT_LOG_FILTER_FIELDS } from './audit-log-filter-fields'

/** duoc-CR-824 (đợt 3b, B15): nhật ký của Sản xuất hiện nhãn tiếng Việt và mở được bản ghi. */
describe('nhật ký thao tác: đối tượng của Sản xuất', () => {
  it('có nhãn tiếng Việt cho định mức, tên pháp lý, giấy tờ pháp lý', () => {
    expect(ENTITY_LABELS.bom).toBe('Định mức')
    expect(ENTITY_LABELS.legal_name).toBe('Tên pháp lý')
    expect(ENTITY_LABELS.legal_document).toBe('Giấy tờ pháp lý')
  })

  it('định mức mở trang bản, tên pháp lý mở trang tên; giấy tờ không có đường mở (id là của giấy, không phải của tên)', () => {
    expect(ENTITY_ROUTES.bom(7)).toBe(appRoutes.production.bomDetail(7))
    expect(ENTITY_ROUTES.legal_name(3)).toBe(appRoutes.production.legalNameDetail(3))
    expect(ENTITY_ROUTES.legal_document).toBeUndefined()
  })

  it('bộ lọc Đối tượng lọc được theo định mức và tên pháp lý', () => {
    const entity = AUDIT_LOG_FILTER_FIELDS.find((f) => f.name === 'entity')
    const values = entity?.options?.map((o) => o.value) ?? []
    expect(values).toEqual(expect.arrayContaining(['bom', 'legal_name']))
  })
})
