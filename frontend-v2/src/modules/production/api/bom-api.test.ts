import { beforeEach, describe, expect, it, vi } from 'vitest'

const post = vi.hoisted(() => vi.fn())
vi.mock('@/core/api', () => ({ apiGet: vi.fn(), apiPost: post, downloadFile: vi.fn() }))

import { bomApi } from './bom-api'

describe('bomApi write calls', () => {
  beforeEach(() => post.mockReset().mockResolvedValue({}))

  it.each([
    ['activate', () => bomApi.activate(5), '/api/boms/5/activate'],
    ['setDefault', () => bomApi.setDefault(5), '/api/boms/5/set-default'],
    ['retire', () => bomApi.retire(5, 'lý do'), '/api/boms/5/retire'],
    ['explode', () => bomApi.explode(5, { qty: 1 }), '/api/boms/5/explode'],
  ])('%s turns the automatic error toast off so the screen toasts once', async (_name, call, url) => {
    await call()
    expect(post).toHaveBeenCalledTimes(1)
    expect(post.mock.calls[0][0]).toBe(url)
    expect(post.mock.calls[0][2]).toEqual({ _silent: true })
  })
})
