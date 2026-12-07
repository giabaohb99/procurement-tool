import { Download, MonitorDown } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import type { VpnAppDownload } from '../types/vpn'

interface VpnAppDownloadCardProps {
  app: VpnAppDownload | undefined
  /** Bản ô nhỏ đứng chung dải số liệu đầu trang Tổng quan quản trị (anh Được 07/12/2026: "dời cục download lên cụm trên"). */
  compact?: boolean
  className?: string
}

const NO_URL_TEXT = 'Chưa cấu hình link tải. Báo quản trị hệ thống để được gửi bộ cài.'

function DownloadButton({ url, small }: { url: string; small?: boolean }) {
  return (
    <Button asChild size={small ? 'sm' : 'default'} className="w-full">
      <a href={url} download>
        <Download aria-hidden />
        {/*  Ô nhỏ chỉ rộng ~1/6 hàng: chữ đầy đủ tràn khỏi thẻ ở khổ 1440px. */}
        {small ? 'Tải cho Windows' : 'Tải xuống cho Windows'}
      </a>
    </Button>
  )
}

/**
 * Cụm tải app nhân viên ở trang Tổng quan Kế toán (duoc-CR-805) — theo trang `/download` của webvpn: tên app, một câu
 * mô tả, nút "Tải xuống cho Windows" trỏ thẳng bộ cài mới nhất do webvpn phát. Link do máy chủ trả
 * (`app.download_url`); chưa cấu hình thì báo thay vì để nút chết. `compact` = ô cùng cỡ thẻ số liệu, không câu mô tả.
 */
export function VpnAppDownloadCard({ app, compact, className }: VpnAppDownloadCardProps) {
  const url = app?.download_url ?? ''
  const name = app?.name ?? 'VPN kế toán'

  if (compact) {
    return (
      <Card className={cn('h-full justify-between gap-2 px-4 py-4', className)}>
        <div className="flex min-h-8 items-center gap-2 text-sm text-muted-foreground">
          <span className="flex size-8 shrink-0 items-center justify-center rounded-md bg-muted">
            <MonitorDown className="size-4" aria-hidden />
          </span>
          <span className="leading-tight">
            Tải ứng dụng
            <span className="block font-medium text-foreground">{name}</span>
          </span>
        </div>
        {url ? <DownloadButton url={url} small /> : <p className="text-xs text-muted-foreground">{NO_URL_TEXT}</p>}
      </Card>
    )
  }

  return (
    <Card className={cn('gap-0 py-0', className)}>
      <CardHeader className="border-b px-4 py-3 [.border-b]:pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <MonitorDown className="size-4 text-muted-foreground" aria-hidden />
          Tải ứng dụng {name}
        </CardTitle>
        <CardDescription>Ứng dụng kết nối VPN tới máy chủ MISA cho nhân viên DEGO Holding.</CardDescription>
      </CardHeader>
      <CardContent className="px-4 py-4">
        {url ? (
          <DownloadButton url={url} />
        ) : (
          <p className="rounded-md bg-muted/50 px-3 py-2 text-sm text-muted-foreground">{NO_URL_TEXT}</p>
        )}
      </CardContent>
    </Card>
  )
}
