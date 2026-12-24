import { QueryClient } from '@tanstack/react-query'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { Attribute } from '../types/attribute'
import { ATTRIBUTE_DRAFT_FIELD, saveProductAttributes, toAttributeDraft, toAttributePatch } from './product-attribute-draft'

const api = vi.hoisted(() => ({ saveOfProduct: vi.fn() }))
vi.mock('../api/attribute-api', () => ({ attributeApi: api }))

const attribute = (data_type: number, unit_id: number | null = null) => ({ id: 1, data_type, unit_id, options: [] }) as unknown as Attribute

describe('toAttributePatch', () => {
  it('sends the right shape for each type', () => {
    expect(toAttributePatch({ 1: { text: ' trơn ' }, 2: { optionId: 7 }, 3: { flag: false }, 4: { number: 0.5, unitId: 9 }, 5: { number: 12, unitId: null } })).toEqual([
      { attribute_id: 1, value: 'trơn' },
      { attribute_id: 2, option_id: 7 },
      { attribute_id: 3, value: false },
      { attribute_id: 4, value: 0.5, unit_id: 9 },
      { attribute_id: 5, value: 12 },
    ])
  })

  it('clears instead of sending an empty value the server would reject', () => {
    expect(toAttributePatch({ 1: { text: '  ' }, 2: { optionId: null }, 3: { flag: null }, 4: { number: 0, unitId: 9 } }))
      .toEqual([1, 2, 3, 4].map((id) => ({ attribute_id: id, clear: true })))
  })

  it('sends nothing for a form that never touched attributes', () => {
    expect(toAttributePatch(undefined)).toEqual([])
    expect(toAttributePatch({})).toEqual([])
  })
})

describe('toAttributeDraft', () => {
  it('shows the number in the unit the user typed, not the base unit', () => {
    expect(toAttributeDraft(attribute(2, 3), { number: '500.0000', input_number: '0.5', unit_id: 9 })).toEqual({ number: 0.5, unitId: 9 })
    expect(toAttributeDraft(attribute(2, 3), null)).toEqual({ number: 0, unitId: 3 })
  })

  it('keeps "Không" apart from not recorded', () => {
    expect(toAttributeDraft(attribute(6), { flag: false })).toEqual({ flag: false })
    expect(toAttributeDraft(attribute(6), null)).toEqual({ flag: null })
  })
})

describe('saveProductAttributes', () => {
  beforeEach(() => {
    api.saveOfProduct.mockReset()
  })

  it('skips the call when nothing changed and empties the draft', async () => {
    const cleared = await saveProductAttributes({ id: 5, values: { [ATTRIBUTE_DRAFT_FIELD]: {} }, queryClient: new QueryClient() })
    expect(api.saveOfProduct).not.toHaveBeenCalled()
    expect(cleared).toEqual({ [ATTRIBUTE_DRAFT_FIELD]: {} })
  })

  it('lets the server error through so the form keeps what was typed', async () => {
    const failure = new Error('400')
    api.saveOfProduct.mockImplementation(async () => { throw failure })
    const caught = await saveProductAttributes({ id: 5, values: { [ATTRIBUTE_DRAFT_FIELD]: { 1: { text: 'a' } } }, queryClient: new QueryClient() }).catch((e: unknown) => e)
    expect(caught).toBe(failure)
  })
})
