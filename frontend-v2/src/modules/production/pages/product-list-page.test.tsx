import { render } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ProductListPage } from './product-list-page'

const state = vi.hoisted(() => ({ perms: new Set<string>(), columns: [] as string[] }))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/shared/crud', () => ({
  CrudListPage: ({ config }: { config: { columns: { key: string }[] } }) => {
    state.columns = config.columns.map((c) => c.key)
    return null
  },
}))

const renderPage = () => render(<MemoryRouter><ProductListPage /></MemoryRouter>)

describe('ProductListPage', () => {
  beforeEach(() => {
    state.perms = new Set(['product.read'])
  })

  it('hides the legal column from people who cannot read legal records, instead of a column full of dashes', () => {
    renderPage()
    expect(state.columns).not.toContain('legal_display')
    expect(state.columns).toContain('has_active_bom')
  })

  it('keeps the legal column for people who can read legal records', () => {
    state.perms.add('legal_name.read')
    renderPage()
    expect(state.columns).toContain('legal_display')
  })
})
