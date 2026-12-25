import { renderHook } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { useBrandOptions } from './use-brand-options'

describe('useBrandOptions', () => {
  it('thủ kho không có quyền Sản phẩm vẫn thấy tên thương hiệu từ dòng tồn (N2)', () => {
    const { result } = renderHook(() =>
      useBrandOptions('HH001', undefined, [
        { brand_id: 1, brand_name: 'IDA' },
        { brand_id: null, brand_name: '' },
      ]),
    )
    expect(result.current).toEqual([{ id: 1, name: 'IDA' }])
  })

  it('chọn thương hiệu A (máy chủ chỉ trả dòng A) thì ô vẫn còn B (n13); đổi mã thì quên', () => {
    const both = [
      { brand_id: 1, brand_name: 'IDA' },
      { brand_id: 2, brand_name: 'ABA' },
    ]
    const { result, rerender } = renderHook(
      ({ code, rows }) => useBrandOptions(code, undefined, rows),
      {
        initialProps: { code: 'HH001', rows: both },
      },
    )
    rerender({ code: 'HH001', rows: [both[0]] })
    expect(result.current.map((b) => b.name)).toEqual(['IDA', 'ABA'])
    rerender({ code: 'HH002', rows: [{ brand_id: 3, brand_name: 'DEGO' }] })
    expect(result.current.map((b) => b.name)).toEqual(['DEGO'])
  })

  it('danh mục Sản phẩm đứng trước, tên trùng id không lặp', () => {
    const { result } = renderHook(() =>
      useBrandOptions(
        'HH001',
        [{ id: 1, name: 'IDA (danh mục)' }],
        [
          { brand_id: 1, brand_name: 'IDA' },
          { brand_id: 2, brand_name: 'ABA' },
        ],
      ),
    )
    expect(result.current).toEqual([
      { id: 1, name: 'IDA (danh mục)' },
      { id: 2, name: 'ABA' },
    ])
  })
})
