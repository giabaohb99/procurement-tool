import { describe, expect, it } from 'vitest'

import { getIssueFixUrl } from './product-report-links'

const row = { id: 7, legal_name_id: 9, stock_unit_id: 3 }
const issue = (key: string, bomId: number | null = null) => ({ key, bom_id: bomId })
const all = () => true
const none = () => false

describe('getIssueFixUrl', () => {
  it('points each issue to the place where it is fixed', () => {
    expect(getIssueFixUrl(row, issue('unnamed_lines', 55), all)).toBe('/production/boms/55')
    expect(getIssueFixUrl(row, issue('no_bom'), all)).toBe('/production/products/7?tab=bom')
    expect(getIssueFixUrl(row, issue('no_legal_name'), all)).toBe('/production/products/7?tab=legal')
    expect(getIssueFixUrl(row, issue('bad_document'), all)).toBe('/production/legal-names/9')
    expect(getIssueFixUrl(row, issue('unit_no_category'), all)).toBe('/production/units/3')
    expect(getIssueFixUrl(row, issue('no_stock_unit'), all)).toBe('/production/products/7')
  })

  it('falls back to the product page when the viewer cannot open the target', () => {
    for (const key of ['no_bom', 'no_legal_name', 'bad_document', 'unit_no_category']) {
      expect(getIssueFixUrl(row, issue(key), none)).toBe('/production/products/7')
    }
  })
})
