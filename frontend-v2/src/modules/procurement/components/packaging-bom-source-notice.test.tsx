// duoc-CR-825 — dải thông báo nguồn định mức: tắt thì không hiện gì, bật thì báo nguồn + số mã chưa phủ.
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as CoreApi from '@/core/api'

import type { PackagingBomSource } from '../types/packaging-cost-types'
import {
  BOM_SOURCE_LEGACY_TEXT,
  BOM_SOURCE_SHARED_TEXT,
  PackagingBomSourceNotice,
} from './packaging-bom-source-notice'

let source: PackagingBomSource | Error = { shared: false, uncovered: 0 }

vi.mock('@/core/api', async (importOriginal) => {
  const actual = await importOriginal<typeof CoreApi>()
  return {
    ...actual,
    apiGet: async (url: string) => {
      if (url !== '/api/packaging-cost/bom-source') throw new Error(`đường lạ ${url}`)
      if (source instanceof Error) throw source
      return source
    },
  }
})

function build(variant?: 'screens' | 'legacy') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <PackagingBomSourceNotice variant={variant} />
    </QueryClientProvider>,
  )
}

describe('PackagingBomSourceNotice', () => {
  beforeEach(() => {
    source = { shared: false, uncovered: 0 }
  })

  it('renders nothing while the switch is off', async () => {
    build()
    await new Promise((resolve) => setTimeout(resolve, 20))
    expect(screen.queryByTestId('packaging-bom-source-notice')).not.toBeInTheDocument()
  })

  it('renders nothing when the request fails (for example 403)', async () => {
    source = new Error('403')
    build()
    await new Promise((resolve) => setTimeout(resolve, 20))
    expect(screen.queryByTestId('packaging-bom-source-notice')).not.toBeInTheDocument()
  })

  it('says the BOM is read from the shared table when the switch is on, without a count at zero', async () => {
    source = { shared: true, uncovered: 0 }
    build()
    expect(await screen.findByText(BOM_SOURCE_SHARED_TEXT)).toBeInTheDocument()
    expect(screen.queryByTestId('packaging-bom-source-uncovered')).not.toBeInTheDocument()
  })

  it('shows how many legacy codes are not covered', async () => {
    source = { shared: true, uncovered: 1234 }
    build()
    const line = await screen.findByTestId('packaging-bom-source-uncovered')
    expect(line).toHaveTextContent('1.234 mã ở định mức bao bì cũ chưa có bản ở phần Sản phẩm nên không được tính.')
  })

  it('uses the legacy-screen wording on the old BOM screen', async () => {
    source = { shared: true, uncovered: 0 }
    build('legacy')
    expect(await screen.findByText(BOM_SOURCE_LEGACY_TEXT)).toBeInTheDocument()
  })
})
