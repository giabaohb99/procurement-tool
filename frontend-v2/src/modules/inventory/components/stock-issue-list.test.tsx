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

  it('adds the line number only when the server message does not already start with it', () => {
    render(
      <StockIssueList
        issues={[
          { rule: 42, level: 'warning', message: 'Dòng 1 thực xuất 1 nhưng ghi 2 seri', line_no: 1 },
          { rule: 43, level: 'warning', message: 'Dòng 2: hàng của người khác chỉ vào ngăn Giữ hộ', line_no: 2 },
          { rule: 10, level: 'warning', message: 'Dòng chuyển của mã A chưa ghi ngăn nhận', line_no: 3 },
          { rule: 42, level: 'warning', message: 'Dòng 12 còn thiếu', line_no: 1 },
        ]}
        tone="warning"
      />,
    )
    expect(screen.getAllByRole('listitem').map((item) => item.textContent)).toEqual([
      'Dòng 1 thực xuất 1 nhưng ghi 2 seri',
      'Dòng 2: hàng của người khác chỉ vào ngăn Giữ hộ',
      'Dòng 3: Dòng chuyển của mã A chưa ghi ngăn nhận',
      'Dòng 1: Dòng 12 còn thiếu',
    ])
  })

  it('draws nothing when there is nothing to say', () => {
    const { container } = render(<StockIssueList issues={[]} tone="warning" />)
    expect(container).toBeEmptyDOMElement()
  })
})
