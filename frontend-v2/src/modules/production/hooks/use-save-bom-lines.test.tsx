import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, renderHook, waitFor } from '@testing-library/react'
import type { ReactNode } from 'react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomDetail } from '../types/bom'
import { canSaveBomLines, MissingLinesSignatureError, useSaveBomLines } from './use-save-bom-lines'

vi.mock('../api/bom-api', () => ({ bomApi: { saveLines: vi.fn() } }))

const detail = (sig: string | undefined) => ({ id: 7, lines_signature: sig, lines: [] }) as unknown as BomDetail

function setup() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  const wrapper = ({ children }: { children: ReactNode }) => <QueryClientProvider client={client}>{children}</QueryClientProvider>
  return { client, ...renderHook(() => useSaveBomLines(), { wrapper }) }
}

beforeEach(() => vi.mocked(bomApi.saveLines).mockReset())

describe('canSaveBomLines', () => {
  it('chỉ bật khi bản đã tải có chữ ký dòng', () => {
    expect(canSaveBomLines(detail('abc123'))).toBe(true)
    expect(canSaveBomLines(detail(undefined))).toBe(false)
    expect(canSaveBomLines(detail(''))).toBe(false)
    expect(canSaveBomLines(null)).toBe(false)
  })
})

describe('useSaveBomLines', () => {
  it('thiếu chữ ký thì không gọi máy chủ và báo lỗi rõ', async () => {
    const { result } = setup()
    await act(async () => {
      await expect(result.current.mutateAsync({ bom: detail(undefined), items: [] })).rejects.toBeInstanceOf(MissingLinesSignatureError)
    })
    expect(bomApi.saveLines).not.toHaveBeenCalled()
  })

  it('gửi kèm chữ ký lúc mở, lưu xong ghi lại chi tiết trả về để lần lưu sau dùng chữ ký MỚI', async () => {
    vi.mocked(bomApi.saveLines).mockResolvedValue(detail('sig-new'))
    const { result, client } = setup()
    client.setQueryData(queryKeys.production.bom(7), detail('sig-old'))
    await act(async () => {
      await result.current.mutateAsync({ bom: detail('sig-old'), items: [] })
    })
    expect(bomApi.saveLines).toHaveBeenCalledWith(7, [], 'sig-old')
    await waitFor(() => expect((client.getQueryData(queryKeys.production.bom(7)) as BomDetail).lines_signature).toBe('sig-new'))
  })

  it('làm mới danh sách bản và lịch sử nhưng KHÔNG làm mới chi tiết (khỏi ghi thêm dấu xem công thức)', async () => {
    vi.mocked(bomApi.saveLines).mockResolvedValue(detail('sig-new'))
    const { result, client } = setup()
    const spy = vi.spyOn(client, 'invalidateQueries')
    await act(async () => {
      await result.current.mutateAsync({ bom: detail('sig-old'), items: [] })
    })
    const calls = spy.mock.calls.map(([filter]) => filter as { queryKey: unknown; predicate?: (q: { queryKey: unknown[] }) => boolean })
    const lists = calls.find((c) => c.queryKey === queryKeys.production.allBoms)
    expect(lists?.predicate?.({ queryKey: ['production', 'boms', 'list', {}] })).toBe(true)
    expect(lists?.predicate?.({ queryKey: queryKeys.production.bom(7) as unknown as unknown[] })).toBe(false)
    expect(calls.some((c) => c.queryKey === queryKeys.production.allProductHistory)).toBe(true)
  })
})
