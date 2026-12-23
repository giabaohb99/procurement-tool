import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { DashboardOverview } from '../api/procurement-dashboard-api'
import { ProcurementDashboardPage } from './procurement-dashboard-page'

let overview: Partial<DashboardOverview> = {}
vi.mock('../hooks/use-procurement-dashboard', () => ({
  useProcurementDashboard: () => ({ data: overview, isLoading: false }),
}))

//  Xem + duyệt YCMH, YCBG; KHÔNG có quyền ĐMH để khỏi vẽ cụm biểu đồ phân tích.
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) =>
      ['purchase_request', 'survey_request'].includes(entity) &&
      ['read', 'approve'].includes(action),
  }),
}))

function build() {
  return render(
    <MemoryRouter>
      <ProcurementDashboardPage />
    </MemoryRouter>,
  )
}

beforeEach(() => {
  overview = { kpi: { pr_pending: 3, sr_pending: 5 }, cost_12m: [], recent_prs: [], alerts: [] }
})

describe('ProcurementDashboardPage — thẻ chờ tôi duyệt (bao-CR-821)', () => {
  it('an approver card says chờ tôi duyệt and opens the list filtered to my pending items', () => {
    overview = { ...overview, my_pending_kpis: ['pr_pending'] }
    build()

    const link = screen.getByRole('link', { name: /YCMH chờ tôi duyệt/ })
    expect(link).toHaveAttribute('href', '/procurement/purchase-requests?my_approval=pending')
  })

  it('a card the server did not switch keeps the old label and no link', () => {
    overview = { ...overview, my_pending_kpis: ['pr_pending'] }
    build()

    expect(screen.getByText('YC báo giá chờ duyệt')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /YC báo giá/ })).toBeNull()
  })
})
