import { beforeEach, describe, expect, it, vi } from 'vitest'

import { showServerNotes } from './server-notes'

const { warning } = vi.hoisted(() => ({ warning: vi.fn() }))
vi.mock('sonner', () => ({ toast: { warning } }))
const shown = () => warning.mock.calls.map(([text]) => text)

beforeEach(() => warning.mockReset())

describe('showServerNotes', () => {
  it('shows each note once and nothing for an empty list', () => {
    showServerNotes([])
    expect(warning).not.toHaveBeenCalled()
    showServerNotes(['a', 'b', 'a'])
    expect(shown()).toEqual(['a', 'b'])
  })

  it('counts the rest when there are too many', () => {
    showServerNotes(['a', 'b', 'c', 'd'])
    expect(shown()).toEqual(['a', 'b', 'c', 'd'])
    warning.mockReset()
    showServerNotes(['a', 'b', 'c', 'd', 'e'])
    expect(shown()).toEqual(['a', 'b', 'c', 'Còn 2 câu nhắc khác'])
  })
})
