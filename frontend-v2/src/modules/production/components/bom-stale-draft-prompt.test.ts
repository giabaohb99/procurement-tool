import { beforeEach, describe, expect, it, vi } from 'vitest'

import { confirm } from '@/shared/ui/confirm-dialog'
import { askReopenAfterStaleDraft } from './bom-stale-draft-prompt'

vi.mock('@/shared/ui/confirm-dialog', () => ({ confirm: vi.fn() }))

const SERVER = 'Nháp này vừa được Trần B sửa lúc 09:30 15/12, hãy mở lại bản mới rồi sửa tiếp'

describe('askReopenAfterStaleDraft', () => {
  beforeEach(() => vi.mocked(confirm).mockReset())

  it('hiện nguyên câu của máy chủ (nêu người sửa và giờ), nói dòng đang gõ vẫn còn', async () => {
    vi.mocked(confirm).mockResolvedValue(true)
    await expect(askReopenAfterStaleDraft(SERVER)).resolves.toBe(true)
    const opts = vi.mocked(confirm).mock.calls[0][0]
    expect(opts.message).toContain('Trần B sửa lúc 09:30 15/12')
    expect(opts.message).toContain('vẫn còn trên màn hình')
    expect(opts).toMatchObject({ confirmLabel: 'Mở lại bản mới', cancelLabel: 'Giữ bản đang gõ', tone: 'default' })
  })

  it('chọn giữ bản đang gõ thì trả false (nơi gọi không được xóa dòng)', async () => {
    vi.mocked(confirm).mockResolvedValue(false)
    await expect(askReopenAfterStaleDraft(SERVER)).resolves.toBe(false)
  })
})
