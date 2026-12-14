import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { DECISION_ACTION_CODE } from '@/shared/constants/statuses'
import type { DecisionEntry } from './decision-api'
import { decisionApi } from './decision-api'
import { DecisionTimeline } from './decision-timeline'

const confirmRow: DecisionEntry = {
  id: 1,
  doc_code: 'CHIDA00119',
  action: DECISION_ACTION_CODE.CONFIRM,
  action_label: 'Chốt',
  actor_user_id: 9,
  actor_name: 'Nhân Viên D',
  actor_role_label: 'Quản lý dữ liệu · Phòng Sản xuất; Chốt mã NCC gia công',
  on_behalf_of: 0,
  created_at: '2026-11-30T09:15:00',
  audit_log_id: 41,
  evidence: [
    { label: 'Mã DEGO', value: 'CPT0114' },
    { label: 'Người nhập', value: 'Hệ thống' },
  ],
  reason: '',
  corrects_id: 0,
  files: [{ link_id: 5, filename: 'bien-ban.pdf', content_type: 'application/pdf', size: 1024 }],
}

function renderTimeline(rows: DecisionEntry[]) {
  vi.spyOn(decisionApi, 'list').mockResolvedValue(rows)
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <DecisionTimeline apiPath="/api/supplier-item-maps" id={3} />
    </QueryClientProvider>,
  )
}

afterEach(() => vi.restoreAllMocks())

describe('DecisionTimeline', () => {
  it('hiện đủ việc, người, vai trò, căn cứ và tệp của một dòng vết', async () => {
    renderTimeline([confirmRow])
    const item = await screen.findByTestId('decision-item')
    expect(within(item).getByText('Chốt')).toBeInTheDocument()
    expect(within(item).getByText('Nhân Viên D')).toBeInTheDocument()
    expect(within(item).getByText(/Quản lý dữ liệu/)).toBeInTheDocument()
    expect(within(item).getByText('CPT0114')).toBeInTheDocument()
    expect(within(item).getByText('bien-ban.pdf')).toBeInTheDocument()
    expect(decisionApi.list).toHaveBeenCalledWith('/api/supplier-item-maps', 3)
  })

  it('hiện lý do và dòng sửa sai trỏ về dòng cũ', async () => {
    renderTimeline([
      confirmRow,
      {
        ...confirmRow,
        id: 2,
        action: DECISION_ACTION_CODE.CORRECT,
        action_label: 'Sửa sai',
        reason: 'Chốt nhầm cặp mã',
        corrects_id: 1,
        evidence: [],
        files: [],
      },
    ])
    const items = await screen.findAllByTestId('decision-item')
    expect(items).toHaveLength(2)
    expect(within(items[1]).getByText('Chốt nhầm cặp mã')).toBeInTheDocument()
    expect(within(items[1]).getByText('Sửa sai dòng vết #1')).toBeInTheDocument()
  })

  it('báo chưa có quyết định khi sổ trống', async () => {
    renderTimeline([])
    expect(await screen.findByText('Chưa có quyết định nào.')).toBeInTheDocument()
  })
})
