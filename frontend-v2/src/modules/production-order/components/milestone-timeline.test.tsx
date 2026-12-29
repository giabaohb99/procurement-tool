import { render, screen, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { MilestoneTimeline, type Milestone } from './milestone-timeline'

const base: Milestone[] = [
  { key: 'need', label: 'Yêu cầu sẵn kho', date: '2027-01-20', kind: 'target' },
  { key: 'sent', label: 'Gửi NCC', date: '2027-01-02', kind: 'done' },
  { key: 'material', label: 'NCC đủ NVL', date: null, kind: 'done', note: '1/2 đơn có ngày' },
  { key: 'expected', label: 'Dự kiến có hàng', date: '2027-01-25', kind: 'plan' },
]
const labels = () => screen.getAllByRole('listitem').map((item) => item.querySelector('p')!.textContent)

describe('MilestoneTimeline', () => {
  it('xếp theo ngày, mốc chưa có ngày đứng cuối ghi Chưa có ngày và vẫn hiện chữ phụ', () => {
    render(<MilestoneTimeline items={base} />)
    expect(labels()).toEqual(['Gửi NCC', 'Yêu cầu sẵn kho', 'Dự kiến có hàng', 'NCC đủ NVL'])
    const last = screen.getAllByRole('listitem').at(-1)!
    expect(within(last).getByText('Chưa có ngày')).toBeInTheDocument()
    expect(within(last).getByText('1/2 đơn có ngày')).toBeInTheDocument()
  })

  it('dự kiến sau ngày yêu cầu: chữ muộn, ngày và đoạn nối màu đỏ', () => {
    render(<MilestoneTimeline items={base} />)
    expect(screen.getByText('Muộn 5 ngày so với yêu cầu')).toBeInTheDocument()
    const plan = screen.getByText('Dự kiến có hàng').closest('li')!
    expect(within(plan).getByText('25/01/2027')).toHaveClass('text-destructive')
    expect(plan.querySelector('span[aria-hidden]')).toHaveClass('border-destructive')
  })

  it('sớm, đúng hẹn; thiếu ngày dự kiến thì không so', () => {
    const withPlan = (date: string | null) => base.map((item) => (item.kind === 'plan' ? { ...item, date } : item))
    const { rerender } = render(<MilestoneTimeline items={withPlan('2027-01-18')} />)
    expect(screen.getByText('Sớm 2 ngày so với yêu cầu')).toBeInTheDocument()
    rerender(<MilestoneTimeline items={withPlan('2027-01-20')} />)
    expect(screen.getByText('Đúng hẹn')).toBeInTheDocument()
    rerender(<MilestoneTimeline items={withPlan(null)} />)
    expect(screen.queryByText(/so với yêu cầu|Đúng hẹn/)).toBeNull()
  })

  it('hai mốc cùng ngày giữ đủ hai mốc, theo thứ tự truyền vào; không đổi mảng gốc', () => {
    const same: Milestone[] = [
      { key: 'b', label: 'NCC đủ NVL', date: '2027-01-02', kind: 'done' },
      { key: 'a', label: 'Gửi NCC', date: '2027-01-02', kind: 'done' },
    ]
    render(<MilestoneTimeline items={same} />)
    expect(labels()).toEqual(['NCC đủ NVL', 'Gửi NCC'])
    expect(same.map((item) => item.key)).toEqual(['b', 'a'])
  })
})
