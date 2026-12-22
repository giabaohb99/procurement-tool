import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { StockIssueList } from './stock-issue-list'

describe('StockIssueList', () => {
  it('keeps blocking errors red and warnings amber, each in its own box', () => {
    render(
      <>
        <StockIssueList issues={[{ rule: 1, level: 'error', message: 'Phiếu chưa chọn loại nhập xuất' }]} tone="error" />
        <StockIssueList issues={[{ rule: 42, level: 'warning', message: 'SN-1 chưa có trong sổ seri', line_no: 2 }]} tone="warning" />
      </>,
    )
    const [errors, warnings] = screen.getAllByRole('list')
    expect(errors.className).toContain('text-destructive')
    expect(warnings).toHaveTextContent('Dòng 2: SN-1 chưa có trong sổ seri')
    expect(warnings.className).toContain('amber')
    expect(warnings.className).not.toContain('destructive')
  })

  it('draws nothing when there is nothing to say', () => {
    const { container } = render(<StockIssueList issues={[]} tone="warning" />)
    expect(container).toBeEmptyDOMElement()
  })
})
