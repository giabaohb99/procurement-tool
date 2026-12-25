import { describe, expect, it } from 'vitest'

import { buildStockDocListParams, OPEN_STATUSES, STATUS_ALL, type StockDocListFilters } from './stock-doc-list-params'

const ALL = 'all'
const base: StockDocListFilters = {
  docType: ALL,
  status: OPEN_STATUSES,
  reasonId: ALL,
  warehouseId: ALL,
  companyId: ALL,
  dateFrom: '',
  dateTo: '',
  q: '',
}

describe('buildStockDocListParams', () => {
  it('defaults to draft and posted docs only', () => {
    expect(buildStockDocListParams(base, ALL)).toEqual({ status__in: '1,2' })
  })

  it('sends nothing for status when the user picks every status', () => {
    expect(buildStockDocListParams({ ...base, status: STATUS_ALL }, ALL)).toEqual({})
  })

  it('sends a single status when one is picked', () => {
    expect(buildStockDocListParams({ ...base, status: '3' }, ALL)).toEqual({ status: 3 })
  })

  it('keeps id 0 as a real value but drops garbage typed into the URL', () => {
    //  Bẫy bảng có bộ lọc (duoc-CR-322): `0` là nhóm chưa gắn, không phải "tất cả".
    const params = buildStockDocListParams({ ...base, companyId: '0', warehouseId: 'abc', reasonId: '-1' }, ALL)
    expect(params.company_id).toBe(0)
    expect(params).not.toHaveProperty('warehouse_id')
    expect(params).not.toHaveProperty('reason_id')
  })

  it('filters by supplier and creator account ids', () => {
    expect(buildStockDocListParams({ ...base, partnerId: '193', createdBy: '1' }, ALL)).toMatchObject({
      partner_id: 193,
      created_by: 1,
    })
    expect(buildStockDocListParams({ ...base, partnerId: ALL, createdBy: 'x' }, ALL)).toEqual({ status__in: '1,2' })
  })

  it('sends transfer_kind only when one is picked, 0 included (D15)', () => {
    expect(buildStockDocListParams({ ...base, transferKind: '1' }, ALL)).toMatchObject({ transfer_kind: 1 })
    expect(buildStockDocListParams({ ...base, transferKind: '0' }, ALL)).toMatchObject({ transfer_kind: 0 })
    expect(buildStockDocListParams({ ...base, transferKind: ALL }, ALL)).not.toHaveProperty('transfer_kind')
  })

  it('trims the keyword and passes the date range through', () => {
    const params = buildStockDocListParams({ ...base, q: '  PN-01 ', dateFrom: '2026-12-01', dateTo: '2026-12-31' }, ALL)
    expect(params).toMatchObject({ q: 'PN-01', date_from: '2026-12-01', date_to: '2026-12-31' })
    expect(buildStockDocListParams({ ...base, q: '   ' }, ALL)).not.toHaveProperty('q')
  })

  it('filters by destination site only when one is picked, and never by a garbage id (phase-02 mục 6)', () => {
    expect(buildStockDocListParams({ ...base, destSiteId: '20' }, 'all').dest_site_id).toBe(20)
    expect(buildStockDocListParams({ ...base, destSiteId: 'all' }, 'all')).not.toHaveProperty('dest_site_id')
    expect(buildStockDocListParams({ ...base, destSiteId: '2x' }, 'all')).not.toHaveProperty('dest_site_id')
  })

  it('sends no_invoice only when the Chưa có số hóa đơn filter is on (đối chiếu vòng 2 mục B5)', () => {
    expect(buildStockDocListParams({ ...base, noInvoice: true }, ALL).no_invoice).toBe(1)
    expect(buildStockDocListParams({ ...base, noInvoice: false }, ALL)).not.toHaveProperty('no_invoice')
    expect(buildStockDocListParams(base, ALL)).not.toHaveProperty('no_invoice')
  })
})
