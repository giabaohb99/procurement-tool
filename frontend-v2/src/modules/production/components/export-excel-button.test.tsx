import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ExportExcelButton } from './export-excel-button'

const state = vi.hoisted(() => ({ download: vi.fn(), toastError: vi.fn() }))
vi.mock('@/core/api', () => ({
  downloadFile: (...args: unknown[]) => state.download(...args),
  extractErrorMessage: () => 'Có lỗi xảy ra, vui lòng thử lại',
}))
vi.mock('sonner', () => ({ toast: { error: (m: string) => state.toastError(m) } }))
vi.mock('@/core/telemetry/track-ui-action', () => ({ trackUiAction: vi.fn() }))

describe('ExportExcelButton', () => {
  beforeEach(() => {
    state.download.mockReset()
    state.toastError.mockReset()
    state.download.mockResolvedValue(undefined)
  })

  it('không vẽ nút khi thiếu quyền xuất', () => {
    render(<ExportExcelButton url="/api/x/export" filename="x.xlsx" params={{}} allowed={false} />)
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).toBeNull()
  })

  it('gửi đúng bộ lọc và thứ tự, bỏ khóa rỗng và mảng rỗng', async () => {
    render(
      <ExportExcelButton
        url="/api/products/export"
        filename="san-pham.xlsx"
        allowed
        params={{ item_role: '4', search: '', status: [], sort_by: 'code', sort_dir: 'asc', brand_id: undefined, has_active_bom: 'false' }}
      />,
    )
    await userEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.download).toHaveBeenCalled())
    expect(state.download).toHaveBeenCalledWith('/api/products/export', 'san-pham.xlsx', {
      item_role: '4',
      sort_by: 'code',
      sort_dir: 'asc',
      has_active_bom: 'false',
    })
  })

  it('bấm đúp chỉ tải một lần', async () => {
    let release: () => void = () => undefined
    state.download.mockReturnValue(new Promise<void>((resolve) => (release = resolve)))
    render(<ExportExcelButton url="/u" filename="f.xlsx" params={{}} allowed />)
    const button = screen.getByRole('button', { name: /Xuất Excel/ })
    button.click()
    button.click()
    await waitFor(() => expect(state.download).toHaveBeenCalledTimes(1))
    release()
  })

  it('lỗi quá trần báo nguyên câu của máy chủ (thân lỗi là blob)', async () => {
    const body = new Blob([JSON.stringify({ success: false, error: { message: 'Quá 5.000 dòng, hãy thu hẹp bộ lọc' } })])
    state.download.mockRejectedValue({ response: { status: 400, data: body } })
    render(<ExportExcelButton url="/u" filename="f.xlsx" params={{}} allowed />)
    await userEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.toastError).toHaveBeenCalledWith('Quá 5.000 dòng, hãy thu hẹp bộ lọc'))
  })

  it('403 báo thiếu quyền bằng lời thường', async () => {
    state.download.mockRejectedValue({ response: { status: 403, data: new Blob(['x']) } })
    render(<ExportExcelButton url="/u" filename="f.xlsx" params={{}} allowed />)
    await userEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.toastError).toHaveBeenCalledWith('Bạn chưa được cấp quyền xuất dữ liệu này.'))
  })
})
