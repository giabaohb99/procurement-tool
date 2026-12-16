import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ProductExportButton } from './product-export-button'

const state = vi.hoisted(() => ({ perms: new Set<string>(), download: vi.fn() }))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/core/api', () => ({
  downloadFile: (...args: unknown[]) => state.download(...args),
  extractErrorMessage: () => 'lỗi',
}))
vi.mock('@/core/telemetry/track-ui-action', () => ({ trackUiAction: vi.fn() }))

const ctx = { listParams: { item_role: '4', include: 'bom,legal', search: 'SP0', has_active_bom: 'false', sort_by: 'code', sort_dir: 'asc' } }

describe('ProductExportButton', () => {
  beforeEach(() => {
    state.perms = new Set(['product.export'])
    state.download.mockReset()
    state.download.mockResolvedValue(undefined)
  })

  it('thiếu product.export thì không có nút (có product.read cũng không thay)', () => {
    state.perms = new Set(['product.read'])
    render(<ProductExportButton ctx={ctx} />)
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).toBeNull()
  })

  it('gọi /api/products/export (không phải export/csv) với đúng bộ lọc, không gửi include', async () => {
    render(<ProductExportButton ctx={ctx} />)
    await userEvent.click(screen.getByRole('button', { name: /Xuất Excel/ }))
    await waitFor(() => expect(state.download).toHaveBeenCalled())
    const [url, , params] = state.download.mock.calls[0]
    expect(url).toBe('/api/products/export')
    expect(params).toEqual({ item_role: '4', search: 'SP0', has_active_bom: 'false', sort_by: 'code', sort_dir: 'asc' })
  })
})
