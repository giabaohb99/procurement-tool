import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { BomExportButton } from './bom-export-button'

const state = vi.hoisted(() => ({ perms: new Set<string>(), download: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/core/api', () => ({
  downloadFile: (...args: unknown[]) => state.download(...args),
  extractErrorMessage: () => 'lỗi',
}))
vi.mock('@/core/telemetry/track-ui-action', () => ({ trackUiAction: vi.fn() }))

const params = { status: [3], q: 'THUUI', sort_by: 'code', sort_dir: 'asc' as const, page: 3, page_size: 20 }

describe('BomExportButton', () => {
  beforeEach(() => {
    state.perms = new Set(['bom.read', 'bom.export'])
    state.download.mockReset()
    state.download.mockResolvedValue(undefined)
  })

  it('cần CẢ bom.read lẫn bom.export: thiếu một trong hai thì không có nút', () => {
    state.perms = new Set(['bom.export'])
    const { unmount } = render(<BomExportButton params={params} />)
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).toBeNull()
    unmount()
    state.perms = new Set(['bom.read'])
    render(<BomExportButton params={params} />)
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).toBeNull()
  })

  it('gửi đúng bộ lọc và thứ tự của danh sách, bỏ page và page_size', async () => {
    render(<BomExportButton params={params} />)
    await userEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.download).toHaveBeenCalled())
    expect(state.download).toHaveBeenCalledWith('/api/boms/export', 'dinh-muc.xlsx', { status: [3], q: 'THUUI', sort_by: 'code', sort_dir: 'asc' })
  })

  it('cỡ gọn của điện thoại vẫn có nhãn đọc được Xuất Excel', () => {
    render(<BomExportButton params={params} compact />)
    expect(screen.getByRole('button', { name: 'Xuất Excel' })).toBeInTheDocument()
  })
})
