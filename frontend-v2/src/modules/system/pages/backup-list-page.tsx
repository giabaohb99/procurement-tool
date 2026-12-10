import {
  Bot,
  Database,
  Scale,
  Download,
  FlaskConical,
  Info,
  Loader2,
  RotateCw,
  Trash2,
} from 'lucide-react'
import { useRef, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { confirm } from '@/shared/ui/confirm-dialog'
import { ConfirmIconButton } from '@/shared/ui/confirm-icon-button'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { ToggleGroup, ToggleGroupItem } from '@/shared/ui/toggle-group'
import { formatDateTime } from '@/shared/utils/format-date'
import { formatFileSize } from '@/shared/utils/format-file-size'

import {
  useAcceptBackupSize,
  useBackups,
  useDeleteBackup,
  useDownloadBackup,
  useRestoreTest,
  useRunBackup,
} from '../hooks/use-backups'
import { SUSPECT_NOTE_PREFIX, type BackupTarget, type DbBackupItem } from '../types/backup'

export function BackupListPage() {
  const { can } = usePermission()
  const canCreate = can('backup', 'create')
  const canDelete = can('backup', 'delete')

  //  ai-CR-139: "DB ERP | DB bot (agent_hub)". DB bot không có nút xóa bản và KHÔNG có nút khôi phục (quay lại DB làm
  //  trên máy chủ bằng scripts/agent_restore.sh); chỉ có "Khôi phục thử" — nạp vào DB tạm, kiểm, rồi xóa.
  const [target, setTarget] = useState<BackupTarget>('erp')
  const isAgent = target === 'agent'
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { data, isLoading, isError, refetch } = useBackups(
    {
      page,
      page_size: pageSize,
    },
    target,
  )
  const agentOff = isAgent && data?.enabled === false

  const runMutation = useRunBackup(target)
  const restoreTestMutation = useRestoreTest()
  const downloadMutation = useDownloadBackup(target)
  const deleteMutation = useDeleteBackup()
  const acceptSizeMutation = useAcceptBackupSize(target)
  //  Chặn bấm đúp: `isPending` chỉ đổi ở lượt vẽ sau (bẫy biểu mẫu duoc-CR-317).
  const acceptBusy = useRef(false)

  const isSuspect = (row: DbBackupItem) => (row.message ?? '').startsWith(SUSPECT_NOTE_PREFIX)
  //  Chuỗi bản đáng ngờ luôn là những bản MỚI NHẤT, nên nằm ở trang đầu — sang trang sau
  //  thì nút ẩn, đúng vì việc cần làm nằm ở trang đầu.
  const hasSuspect = (data?.items ?? []).some(isSuspect)

  const handleAcceptSize = async () => {
    if (acceptBusy.current) return
    acceptBusy.current = true
    try {
      const ok = await confirm({
        title: 'Chấp nhận cỡ mới của CSDL?',
        message:
          'Dùng khi CSDL nhỏ đi là HỢP LỆ (vừa dọn dữ liệu, xóa bảng tạm…). Hệ thống gỡ dấu đáng ngờ, và lượt sao lưu sau sẽ được dọn các bản to cũ theo số bản giữ lại — các bản đó bị xóa hẳn. Nếu CSDL nhỏ đi mà không rõ lý do, đừng bấm: hãy kiểm tra dữ liệu trước.',
        confirmLabel: 'Chấp nhận cỡ mới',
      })
      if (ok) await acceptSizeMutation.mutateAsync()
    } catch {
      //  `http-client` đã toast câu lỗi của máy chủ.
    } finally {
      acceptBusy.current = false
    }
  }

  const columns: DataTableColumn<DbBackupItem>[] = [
    {
      key: 'id',
      header: '#',
      width: 60,
      hideable: false,
      cell: (r) => <span className="text-xs text-muted-foreground font-mono">#{r.id}</span>,
    },
    {
      key: 'started_at',
      header: 'Thời gian sao lưu',
      width: 170,
      cell: (r) => (
        <span className="font-medium text-foreground">
          {formatDateTime(r.started_at || r.created_at) || '—'}
        </span>
      ),
    },
    {
      key: 'source',
      header: 'Nguồn',
      width: 110,
      cell: (r) => (
        <div className="flex flex-wrap items-center gap-1">
          <Badge
            variant={r.source === 'manual' ? 'default' : 'secondary'}
            className={r.source === 'manual' ? 'bg-emerald-600 hover:bg-emerald-700' : ''}
          >
            {r.source === 'manual' ? 'Bấm tay' : 'Tự động'}
          </Badge>
          {r.kind === 'restore_test' && <Badge variant="outline">Khôi phục thử</Badge>}
          {r.part === 'customs' && <Badge variant="outline">{r.part_label || 'Tra cứu thị trường'}</Badge>}
        </div>
      ),
    },
    {
      key: 'status',
      header: 'Trạng thái',
      width: 130,
      cell: (r) => {
        if (r.status === 'running') {
          return (
            <Badge variant="outline" className="border-amber-500 text-amber-600 bg-amber-50 gap-1 animate-pulse">
              <Loader2 className="size-3 animate-spin" />
              Đang chạy...
            </Badge>
          )
        }
        if (r.status === 'success') {
          return (
            <Badge variant="outline" className="border-emerald-500 text-emerald-600 bg-emerald-50">
              Thành công
            </Badge>
          )
        }
        return (
          <Badge variant="destructive">
            Thất bại
          </Badge>
        )
      },
    },
    {
      key: 'size_bytes',
      header: 'Dung lượng',
      width: 110,
      cell: (r) => (
        <span className="font-mono text-xs text-foreground font-medium">
          {formatFileSize(r.size_bytes)}
        </span>
      ),
    },
    {
      key: 'created_by_name',
      header: 'Người thực hiện',
      width: 170,
      cell: (r) => r.created_by_name || 'Hệ thống (tự động)',
    },
    {
      key: 'message',
      header: 'Ghi chú / Thông báo',
      width: 250,
      wrap: true,
      cell: (r) => (
        <span
          className={
            r.status === 'failed'
              ? 'text-destructive font-medium'
              : isSuspect(r)
                ? 'font-medium text-amber-700 dark:text-amber-400'
                : 'text-muted-foreground'
          }
        >
          {r.message || '—'}
        </span>
      ),
    },
    {
      key: 'actions',
      header: 'Thao tác',
      width: 110,
      hideable: false,
      cell: (r) => (
        <div className="flex items-center justify-center gap-1">
          {r.status === 'success' && r.file_key && r.kind !== 'restore_test' && (
            <Button
              variant="ghost"
              size="sm"
              className="h-8 w-8 p-0"
              title="Tải bản sao lưu về"
              disabled={downloadMutation.isPending}
              onClick={() => downloadMutation.mutate(r.id)}
            >
              <Download className="size-4 text-primary" />
            </Button>
          )}

          {canDelete && !isAgent && r.status !== 'running' && (
            <ConfirmIconButton
              icon={Trash2}
              title="Xóa bản sao lưu"
              confirmTitle="Xóa bản sao lưu CSDL này?"
              confirmDescription="Tệp sao lưu trên kho lưu trữ riêng cũng sẽ bị xóa vĩnh viễn. Hành động này không thể hoàn tác."
              destructive
              disabled={deleteMutation.isPending}
              onConfirm={() => deleteMutation.mutate(r.id)}
            />
          )}
        </div>
      ),
    },
  ]

  return (
    <PageContainer fill>
      <PageHeader
        title="Sao lưu CSDL"
        description={
          isAgent
            ? 'Quản lý và tạo bản sao lưu cơ sở dữ liệu hệ thống'
            : 'Bản chính sao lưu tự động hai lần mỗi ngày. Dữ liệu tra cứu thị trường là bản riêng, không sao lưu tự động: bấm Sao lưu ngay sau mỗi đợt nạp lớn để chụp (bỏ qua nếu không đổi). Khôi phục cần nạp bản chính rồi bản tra cứu thị trường mới nhất.'
        }
        actions={
          <div className="flex items-center gap-2">
            <ToggleGroup
              type="single"
              variant="outline"
              value={target}
              onValueChange={(next) => {
                if (!next) return
                setTarget(next as BackupTarget)
                setPage(1)
              }}
            >
              <ToggleGroupItem value="erp">
                <Database className="size-4" />
                DB ERP
              </ToggleGroupItem>
              <ToggleGroupItem value="agent">
                <Bot className="size-4" />
                DB bot (agent_hub)
              </ToggleGroupItem>
            </ToggleGroup>
            <Button
              variant="outline"
              size="sm"
              onClick={() => refetch()}
              title="Làm mới danh sách"
            >
              <RotateCw className="size-4" />
            </Button>

            {canDelete && hasSuspect && !agentOff && (
              <Button
                variant="outline"
                onClick={handleAcceptSize}
                disabled={acceptSizeMutation.isPending}
                className="gap-2"
                title="CSDL nhỏ đi hợp lệ — gỡ dấu đáng ngờ để hệ thống dọn bản cũ lại như thường"
              >
                <Scale className="size-4" />
                Chấp nhận cỡ mới
              </Button>
            )}

            {canCreate && isAgent && (
              <Button
                variant="outline"
                onClick={() => restoreTestMutation.mutate()}
                disabled={restoreTestMutation.isPending || agentOff}
                className="gap-2"
                title="Nạp thử bản mới nhất vào DB tạm, kiểm rồi xóa — không đụng DB đang chạy"
              >
                <FlaskConical className="size-4" />
                Khôi phục thử
              </Button>
            )}

            {canCreate && (
              <Button
                onClick={() => runMutation.mutate()}
                disabled={runMutation.isPending || agentOff}
                className="gap-2"
              >
                {runMutation.isPending ? (
                  <Loader2 className="size-4 animate-spin" />
                ) : (
                  <Database className="size-4" />
                )}
                Sao lưu ngay
              </Button>
            )}
          </div>
        }
      />

      {/* Info Banner */}
      {isAgent ? (
        <div className="mb-4 flex items-start gap-3 rounded-lg border border-blue-200 bg-blue-50/70 p-4 text-xs text-blue-900 dark:border-blue-900/50 dark:bg-blue-950/30 dark:text-blue-200">
          <Info className="mt-0.5 size-4 shrink-0 text-blue-600 dark:text-blue-400" />
          {agentOff ? (
            <p>
              Bot đang chạy chung DB ERP ở môi trường này — bảng của bot đã nằm trong bản sao lưu <strong>DB ERP</strong>, không có bản
              riêng.
            </p>
          ) : (
            <div className="space-y-1">
              <p className="font-semibold text-sm">Sao lưu DB của bot ({data?.db_name ?? 'agent_hub'}):</p>
              <p>
                Tự động lúc <strong className="font-semibold">01:20</strong> (và 13:20 ở prod), giữ{' '}
                <strong className="font-semibold">{data?.keep ?? 30} bản</strong> mới nhất. Quá{' '}
                {data?.stale_hours ?? 26} giờ không có bản thành công, hoặc sao lưu lỗi, bot nhắn người quản lý bot.
              </p>
              <p>
                Mỗi chủ nhật bot tự <strong>khôi phục thử</strong> bản mới nhất vào DB tạm rồi xóa. Không có nút khôi phục trên web —
                quay lại DB làm trên máy chủ theo quy trình trong tài liệu vận hành.
              </p>
            </div>
          )}
        </div>
      ) : (
      <div className="mb-4 flex items-start gap-3 rounded-lg border border-blue-200 bg-blue-50/70 p-4 text-xs text-blue-900 dark:border-blue-900/50 dark:bg-blue-950/30 dark:text-blue-200">
        <Info className="mt-0.5 size-4 shrink-0 text-blue-600 dark:text-blue-400" />
        <div className="space-y-1">
          <p className="font-semibold text-sm">Cơ chế sao lưu dữ liệu tự động:</p>
          <p>
            Hệ thống tự động sao lưu CSDL <strong className="font-semibold">2 lần/ngày</strong> (vào lúc{' '}
            <strong className="font-semibold">01:00</strong> và <strong className="font-semibold">13:00</strong>, giờ VN) và tự động tải tệp nén mã hóa lên kho lưu trữ riêng.
          </p>
          <p>
            Hệ thống tự động giữ lại tối đa <strong className="font-semibold">{data?.keep ?? 30} bản sao lưu mới nhất</strong>, các bản cũ hơn sẽ tự giải phóng. Tệp tải về được bảo mật bằng liên kết tạm thời hết hạn sau 10 phút.
          </p>
        </div>
      </div>
      )}

      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => String(r.id)}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => refetch()}
          emptyMessage={isAgent ? 'Chưa có bản sao lưu DB bot nào.' : 'Chưa có bản sao lưu CSDL nào.'}
          storageKey="system.backups"
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'bản sao lưu',
          }}
        />
      </Card>
    </PageContainer>
  )
}
