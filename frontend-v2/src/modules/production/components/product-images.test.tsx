import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { expect, it, vi } from 'vitest'

import { ProductImages } from './product-images'

const api = vi.hoisted(() => ({
  listAttachments: vi.fn(),
  uploadAttachments: vi.fn(),
  patch: vi.fn(),
  fetchBlobUrl: vi.fn(),
  manage: true,
}))
vi.mock('@/core/api', () => ({ apiPatch: api.patch, fetchBlobUrl: api.fetchBlobUrl }))
vi.mock('@/modules/procurement/api/purchase-request-support-api', () => ({
  purchaseRequestSupportApi: api,
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => api.manage }),
}))

function build(manage: boolean) {
  api.manage = manage
  const client = new QueryClient()
  render(
    <QueryClientProvider client={client}>
      <ProductImages productId={17} />
    </QueryClientProvider>,
  )
  return client
}

it('chặn tệp sai, tải ảnh đúng sản phẩm và làm mới danh sách', async () => {
  api.listAttachments.mockResolvedValue([])
  const client = build(true)
  const invalidate = vi.spyOn(client, 'invalidateQueries')
  await screen.findByText('Sản phẩm chưa có ảnh.')
  const input = screen.getByLabelText('Chọn ảnh sản phẩm')
  fireEvent.change(input, { target: { files: [new File(['x'], 'a.pdf')] } })
  expect(api.uploadAttachments).not.toHaveBeenCalled()
  const files = [new File(['x'], 'a.jpg'), new File(['y'], 'b.webp')]
  fireEvent.change(input, { target: { files } })
  await waitFor(() => expect(api.uploadAttachments).toHaveBeenCalledWith('product', 17, files))
  expect(invalidate).toHaveBeenCalledWith({ queryKey: ['crud', '/api/products', {}] })
})

it('đưa ảnh được chọn lên đầu theo mã liên kết', async () => {
  api.listAttachments.mockResolvedValue(
    [4, 7, 9].map((id) => ({ id, filename: id + '.jpg', url: '/' + id })),
  )
  build(true)
  await screen.findByText('Ảnh đại diện')
  for (const button of screen.getAllByRole('button')) {
    expect(button).toHaveAttribute('type', 'button')
  }
  fireEvent.click((await screen.findAllByText('Đặt làm đại diện'))[0])
  await waitFor(() =>
    expect(api.patch).toHaveBeenCalledWith('/api/attachments/reorder', {
      entity: 'product',
      entity_id: 17,
      ordered_link_ids: [7, 4, 9],
    }),
  )
})

it('người chỉ đọc xem được ảnh nhưng không có nút tải và gỡ', async () => {
  api.listAttachments.mockResolvedValue([{ id: 1, url: '/a', filename: 'a.jpg' }])
  build(false)
  await screen.findByAltText('a.jpg')
  expect(screen.queryByRole('button')).toBeNull()
})

it('đọc lại ảnh WebP qua API khi đường dẫn kho lỗi và mở ảnh lớn bằng cùng nguồn', async () => {
  api.listAttachments.mockResolvedValue([
    { id: 23, url: '/api/uploads/a.webp', filename: 'a.webp' },
  ])
  api.fetchBlobUrl.mockResolvedValue('blob:preview')
  build(false)
  fireEvent.error(await screen.findByAltText('a.webp'))
  const img = await screen.findByAltText('a.webp')
  expect(api.fetchBlobUrl).toHaveBeenCalledWith('/api/attachments/23/view')
  expect(img).toHaveAttribute('src', 'blob:preview')
  expect(img.closest('a')).toHaveAttribute('href', 'blob:preview')
})

it('đọc ảnh đại diện trên danh sách theo mã liên kết khi đường dẫn kho lỗi', async () => {
  const { ProductThumbnail } = await import('./product-thumbnail')
  api.fetchBlobUrl.mockResolvedValue('blob:cover')
  const { container } = render(
    <ProductThumbnail
      product={{ thumbnail_url: '/bad', thumbnail_link_id: 73 }}
      className="size-8"
    />,
  )
  fireEvent.error(screen.getByRole('presentation'))
  await waitFor(() => expect(container.querySelector('img')).toHaveAttribute('src', 'blob:cover'))
  expect(api.fetchBlobUrl).toHaveBeenCalledWith('/api/attachments/73/view')
})

it('kéo ảnh thứ nhất xuống thứ hai và giữ nguyên các ảnh còn lại', async () => {
  api.patch.mockClear()
  let rejectSave!: (error: Error) => void
  api.patch.mockReturnValueOnce(
    new Promise((_, reject) => {
      rejectSave = reject
    }),
  )
  api.listAttachments.mockResolvedValue(
    [4, 7, 9].map((id) => ({ id, filename: id + '.jpg', url: '/' + id })),
  )
  const rect = vi
    .spyOn(HTMLElement.prototype, 'getBoundingClientRect')
    .mockImplementation(function (this: HTMLElement) {
      const index =
        this.tagName === 'FIGURE' ? Array.from(this.parentElement!.children).indexOf(this) : 0
      return new DOMRect(index * 250, 0, 240, 180)
    })
  try {
    build(true)
    const handle = await screen.findByRole('button', { name: 'Di chuyển 4.jpg' })
    fireEvent.pointerDown(handle, { isPrimary: true, button: 0, clientX: 10, clientY: 10 })
    fireEvent.pointerMove(document, { clientX: 30, clientY: 10 })
    fireEvent.pointerMove(document, { clientX: 270, clientY: 10 })
    fireEvent.pointerUp(document, { clientX: 270, clientY: 10 })
    const order = () => screen.getAllByRole('img').map((img) => img.getAttribute('alt'))
    expect(order()).toEqual(['7.jpg', '4.jpg', '9.jpg'])
    await waitFor(() =>
      expect(api.patch).toHaveBeenCalledWith('/api/attachments/reorder', {
        entity: 'product',
        entity_id: 17,
        ordered_link_ids: [7, 4, 9],
      }),
    )
    expect(order()).toEqual(['7.jpg', '4.jpg', '9.jpg'])
    rejectSave(new Error('Không lưu được'))
    await waitFor(() => expect(order()).toEqual(['4.jpg', '7.jpg', '9.jpg']))
  } finally {
    rect.mockRestore()
  }
})
