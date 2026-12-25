import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HelpArticleButton, helpHeaderAction } from './help-article-button'

afterEach(() => {
  vi.unstubAllEnvs()
})

describe('HelpArticleButton', () => {
  it('opens the article in a new tab', () => {
    vi.stubEnv('VITE_HELP_URL', 'https://help.example.vn')
    render(<HelpArticleButton article="unitSuggestion" />)
    const link = screen.getByRole('link', { name: /Hướng dẫn/ })
    expect(link).toHaveAttribute('href', 'https://help.example.vn/kho-dien-don-vi-cho-ma-chua-co-don-vi')
    expect(link).toHaveAttribute('target', '_blank')
    expect(link).toHaveAttribute('rel', 'noreferrer')
  })

  it('draws nothing when the help center is not configured', () => {
    vi.stubEnv('VITE_HELP_URL', '')
    const { container } = render(<HelpArticleButton article="unitSuggestion" />)
    expect(container).toBeEmptyDOMElement()
  })
})

describe('helpHeaderAction', () => {
  it('is left out of the header list when the help center is not configured', () => {
    vi.stubEnv('VITE_HELP_URL', '')
    expect(helpHeaderAction('receiving')).toBeNull()
  })

  it('is a utility action when configured', () => {
    vi.stubEnv('VITE_HELP_URL', 'https://help.example.vn')
    expect(helpHeaderAction('receiving')).toMatchObject({ key: 'help', group: 'utility' })
  })
})
