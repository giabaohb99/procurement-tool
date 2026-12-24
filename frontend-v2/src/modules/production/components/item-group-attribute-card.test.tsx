import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ItemGroupAttributeCard } from './item-group-attribute-card'

const state = vi.hoisted(() => ({ can: true, replace: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({ usePermission: () => ({ can: () => state.can }) }))
vi.mock('../hooks/use-attributes', () => ({
  useGroupAttributes: () => ({ data: [{ attribute_id: 1, name: 'Cổ chai', is_active: true, is_required: true }, { attribute_id: 2, name: 'Màu', is_active: true, is_required: false }], isLoading: false }),
  useAttributes: () => ({ data: [] }),
  useAttributeUsage: () => ({ data: [] }),
  useItemGroupRefs: () => ({ data: [] }),
  useAttributeMutations: () => ({ replaceOfGroup: { mutateAsync: state.replace, isPending: false }, copyToGroup: { mutateAsync: vi.fn(), isPending: false } }),
}))

const show = () => render(<MemoryRouter><ItemGroupAttributeCard group={{ id: 31, code: 'PL031', name: 'Chai', is_active: true }} /></MemoryRouter>)

describe('ItemGroupAttributeCard', () => {
  beforeEach(() => { state.can = true; state.replace.mockReset().mockResolvedValue([]) })

  it('sends the whole set in the new order when a box is moved', () => {
    show()
    fireEvent.click(screen.getByRole('button', { name: 'Đưa Màu lên' }))
    expect(state.replace).toHaveBeenCalledWith({ groupId: 31, attributeIds: [2, 1] })
  })

  it('writes once for a double click', () => {
    state.replace.mockReturnValue(new Promise(() => undefined))
    show()
    const button = screen.getByRole('button', { name: 'Bỏ Cổ chai' })
    fireEvent.click(button)
    fireEvent.click(button)
    expect(state.replace).toHaveBeenCalledTimes(1)
    expect(state.replace).toHaveBeenCalledWith({ groupId: 31, attributeIds: [2] })
  })

  it('turns a required box on and off without touching the set or the order', () => {
    show()
    fireEvent.click(screen.getByRole('checkbox', { name: 'Bắt buộc nhập Màu' }))
    expect(state.replace).toHaveBeenCalledWith({ groupId: 31, attributeIds: [1, 2], requiredIds: [1, 2] })
  })

  it('clears the last required box with an empty list, not with "leave as is"', () => {
    show()
    fireEvent.click(screen.getByRole('checkbox', { name: 'Bắt buộc nhập Cổ chai' }))
    expect(state.replace).toHaveBeenCalledWith({ groupId: 31, attributeIds: [1, 2], requiredIds: [] })
  })

  it('is read only without product.approve', () => {
    state.can = false
    show()
    expect(screen.getByText('Cổ chai')).toBeInTheDocument()
    expect(screen.getByText('Bắt buộc')).toBeInTheDocument()
    expect(screen.queryByRole('checkbox')).toBeNull()
    expect(screen.queryByRole('button')).toBeNull()
  })
})
