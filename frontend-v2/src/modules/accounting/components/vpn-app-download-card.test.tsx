import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { VpnAppDownloadCard } from './vpn-app-download-card'

describe('VpnAppDownloadCard', () => {
  it('links the Windows button straight to the installer url the server returns', () => {
    render(<VpnAppDownloadCard app={{ name: 'Dego Ketoan', download_url: 'https://apivpn.test/app-install/download' }} />)
    const link = screen.getByRole('link', { name: /Tải xuống cho Windows/ })
    expect(link.getAttribute('href')).toBe('https://apivpn.test/app-install/download')
    expect(screen.getByText(/Tải ứng dụng Dego Ketoan/)).toBeTruthy()
  })

  it('shows who to ask instead of a dead button when no url is configured', () => {
    render(<VpnAppDownloadCard app={{ name: 'Dego Ketoan', download_url: '' }} />)
    expect(screen.queryByRole('link')).toBeNull()
    expect(screen.getByText(/Chưa cấu hình link tải/)).toBeTruthy()
  })

  it('compact tile in the stat row keeps the same installer link and the no-url notice', () => {
    const { unmount } = render(
      <VpnAppDownloadCard compact app={{ name: 'Dego Ketoan', download_url: 'https://apivpn.test/app-install/download' }} />,
    )
    expect(screen.getByRole('link', { name: /Tải cho Windows/ }).getAttribute('href')).toBe(
      'https://apivpn.test/app-install/download',
    )
    unmount()
    render(<VpnAppDownloadCard compact app={{ name: 'Dego Ketoan', download_url: '' }} />)
    expect(screen.queryByRole('link')).toBeNull()
    expect(screen.getByText(/Chưa cấu hình link tải/)).toBeTruthy()
  })

  it('still renders while the overview is loading (app undefined)', () => {
    render(<VpnAppDownloadCard app={undefined} />)
    expect(screen.queryByRole('link')).toBeNull()
  })
})
