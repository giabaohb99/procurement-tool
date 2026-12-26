import { render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'

import { DATA_SOURCE } from '../api/data-source'
import { MockDataBanner } from './mock-data-banner'

const saved = { ...DATA_SOURCE }
afterEach(() => Object.assign(DATA_SOURCE, saved))

describe('MockDataBanner', () => {
  it('hiện khi còn một khu chạy dữ liệu mẫu, mất khi mọi khu đã sang API', () => {
    DATA_SOURCE.order = 'mock'
    DATA_SOURCE.request = 'api'
    const { rerender } = render(<MockDataBanner areas={['request', 'order']} />)
    expect(screen.getByRole('note')).toHaveTextContent('đang dùng dữ liệu mẫu')
    DATA_SOURCE.order = 'api'
    rerender(<MockDataBanner areas={['request', 'order']} />)
    expect(screen.queryByRole('note')).toBeNull()
  })
})
