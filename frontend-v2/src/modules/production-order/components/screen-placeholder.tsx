import { PageHeader } from '@/shared/ui/page-header'

/** Trang giữ chỗ trong lúc dựng màn; xóa khi mọi trang của thư mục đã có màn thật. */
export function ScreenPlaceholder({ title, description }: { title: string; description?: string }) {
  return (
    <div className="space-y-4">
      <PageHeader title={title} description={description} />
      <p className="text-sm text-muted-foreground">Màn này đang được dựng.</p>
    </div>
  )
}
