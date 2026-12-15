import { describe, expect, it } from 'vitest'

import { appRoutes } from '@/shared/constants/app-routes'
import { CAC_LOAI, ENTITY_LABELS, entityLink } from './entity-link'

describe('entity-link', () => {
  it('labels stock docs and links them to the inventory doc detail screen', () => {
    //  bao-CR-810: hộp việc, chuông và thẻ việc của nhân sự đều tra nhãn và đường ở đây.
    expect(ENTITY_LABELS.stock_doc).toBe('Phiếu kho')
    expect(entityLink('stock_doc', 45)).toBe('/inventory/docs/45')
    expect(entityLink('stock_doc', 45)).toBe(appRoutes.inventory.stockDocDetail(45))
  })

  it('lists stock docs among the entity types the engine switch screen shows', () => {
    expect(CAC_LOAI).toContain('stock_doc')
  })

  it('returns an empty link for an entity without a v2 detail screen, so callers render plain text', () => {
    expect(entityLink('survey', 3)).toBe('')
    expect(entityLink('', 3)).toBe('')
    expect(entityLink('constructor', 3)).toBe('')
  })

  it('keeps existing routes untouched', () => {
    expect(entityLink('document', 196)).toBe(appRoutes.document.documentDetail(196))
    expect(entityLink('leave_request', 7)).toBe(appRoutes.hr.leaveRequestDetail(7))
  })
})
