import {
  AlertTriangle,
  Check,
  Clock,
  CornerUpLeft,
  ExternalLink,
  MessageSquare,
  UserCheck,
  X,
} from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { RadioGroup, RadioGroupItem } from '@/shared/ui/radio-group'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { ENTITY_LABELS, entityLink } from '../helpers/entity-link'
import { useApprovalAction, type ApprovalActionKind } from '../hooks/use-approvals'
import type { MyTask } from '../types/approval'

interface ApprovalActionDialogProps {
  task: MyTask
  open: boolean
  onOpenChange: (open: boolean) => void
  /**
   * Thẻ chọn sẵn khi mở hộp. Màn có hai nút riêng *Duyệt* / *Từ chối* (phiếu kho, phase-02 mục 12.5) truyền thẻ của nút vừa
   * bấm; nơi gọi phải dựng lại hộp mỗi lần mở (gắn điều kiện mở hoặc `key`) để giá trị này có hiệu lực.
   */
  initialKind?: ApprovalActionKind
}

/** Ba việc BẮT BUỘC nêu lý do — backend chặn, giao diện nói trước cho đỡ mất công. */
const CAN_LY_DO: ApprovalActionKind[] = ['reject', 'return', 'withdraw']

/**
 * Trần độ dài, phải khớp `DAI_TOI_DA_LY_DO` / `DAI_TOI_DA_Y_KIEN` ở
 * `backend/app/modules/approval/instance_controller.py`.
 *
 * `1000` là ĐÚNG bề rộng cột `finish_reason`. Trước 24/08/2026 không nơi nào
 * chặn: dán một đoạn dài vào ô lý do là nhận `500` trần, log ghi
 * `Data too long for column`.
 */
const MAX_REASON_LENGTH = 1000
const MAX_COMMENT_LENGTH = 5000

/** Nhãn trên NÚT XÁC NHẬN — câu mệnh lệnh, khác nhãn trên thẻ chọn. */
const CONFIRM_LABELS: Record<ApprovalActionKind, string> = {
  approve: 'Duyệt phiếu',
  reject: 'Từ chối phiếu',
  return: 'Trả lại người nộp',
  withdraw: 'Rút phiếu',
  comment: 'Gửi ý kiến',
}

/** Bốn việc bày thành thẻ chọn. "Rút" không nằm đây: đó là việc của người nộp, có hộp riêng. */
type CardKind = Exclude<ApprovalActionKind, 'withdraw'>

interface ActionCard {
  kind: CardKind
  icon: React.ComponentType<{ className?: string }>
  title: string
  consequence: string
  /** Việc phá phiếu: viền đỏ lúc chọn, để không bấm nhầm mà không hay. */
  destructive?: boolean
}

const ACTION_CARDS: Record<CardKind, ActionCard> = {
  approve: {
    kind: 'approve',
    icon: Check,
    title: 'Duyệt',
    consequence: 'Phiếu chuyển sang bước kế tiếp.',
  },
  return: {
    kind: 'return',
    icon: CornerUpLeft,
    title: 'Trả lại',
    consequence: 'Phiếu còn sống — người nộp sửa rồi gửi lại.',
  },
  reject: {
    kind: 'reject',
    icon: X,
    title: 'Từ chối',
    consequence: 'Phiếu dừng hẳn — phải làm phiếu mới.',
    destructive: true,
  },
  comment: {
    kind: 'comment',
    icon: MessageSquare,
    title: 'Ghi ý kiến',
    consequence: 'Không đổi trạng thái phiếu.',
  },
}

interface EntityActionProfile {
  /** Thẻ nào được bày, theo đúng thứ tự trên lưới. */
  kinds: CardKind[]
  /** Câu hậu quả riêng của loại chứng từ này, đè câu chung. */
  consequences?: Partial<Record<CardKind, string>>
}

const DEFAULT_ACTION_PROFILE: EntityActionProfile = {
  kinds: ['approve', 'return', 'reject', 'comment'],
}

/**
 * Loại chứng từ nào bày thẻ khác bộ chung. Thêm một loại = thêm một dòng ở đây.
 *
 * `stock_doc` (bao-CR-810, thiết kế Kho phase-02 mục 12.4): phiếu kho **xác nhận trước, duyệt sau**, kết cục duyệt
 * không đổi phiếu. Không có *Trả lại* vì phiếu đã xác nhận không có đường gửi lại (máy chủ cũng chặn bằng
 * `HookVeto`); *Từ chối* chỉ báo người lập và quản lý kho, họ tự hủy phiếu hoặc lập phiếu điều chỉnh.
 */
const ACTION_PROFILE_BY_ENTITY: Record<string, EntityActionProfile> = {
  stock_doc: {
    kinds: ['approve', 'reject', 'comment'],
    consequences: { reject: 'Phiếu kho giữ nguyên; người lập và quản lý kho được báo.' },
  },
}

function getActionCards(entity: string): ActionCard[] {
  const profile = Object.hasOwn(ACTION_PROFILE_BY_ENTITY, entity)
    ? ACTION_PROFILE_BY_ENTITY[entity]
    : DEFAULT_ACTION_PROFILE
  return profile.kinds.map((kind) => {
    const card = ACTION_CARDS[kind]
    const consequence = profile.consequences?.[kind]
    return consequence ? { ...card, consequence } : card
  })
}

/**
 * Bấm duyệt / từ chối / trả lại ngay trên hộp việc, không phải mở từng phiếu.
 *
 * **Từ chối** khác **trả lại**, và hộp thoại phải nói ra: từ chối là phiếu chết
 * hẳn, phải làm phiếu mới; trả lại là phiếu còn sống, người nộp sửa rồi gửi
 * lại. Gộp hai nút làm một là người duyệt bấm nhầm và người nộp mất cả phiếu.
 *
 * Vì thế bốn việc bày thành **thẻ chọn**, mỗi thẻ tự mang câu hậu quả của nó,
 * chứ không phải bốn cái nút. Bản cũ dùng nút: thẻ "Duyệt" đang chọn trông y hệt
 * nút "Duyệt" ở chân hộp thoại, nên một hộp thoại có hai nút xanh cùng tên và
 * người dùng không biết cái nào mới thật sự ký. Nút xác nhận nay chỉ có một, và
 * nhãn của nó đổi theo việc đang chọn.
 *
 * Bộ thẻ và câu hậu quả đổi theo loại chứng từ của việc (`task.entity`), xem `ACTION_PROFILE_BY_ENTITY`: mọi chỗ gọi
 * (hộp việc, tab duyệt văn bản, màn phiếu kho) đều truyền nguyên `MyTask` nên không cần prop riêng.
 */
export function ApprovalActionDialog({ task, open, onOpenChange, initialKind = 'approve' }: ApprovalActionDialogProps) {
  const [kind, setKind] = useState<ApprovalActionKind>(initialKind)
  const [text, setText] = useState('')
  //  Truyền `entity` để hook nạp lại luôn dữ liệu CHỨNG TỪ, không chỉ phiên duyệt
  //  — không thì trang chi tiết còn hiện trạng thái cũ tới lúc người dùng tự F5.
  const action = useApprovalAction(task.instance_id, task.entity)
  const cards = getActionCards(task.entity)

  const canLyDo = CAN_LY_DO.includes(kind)
  const missingReason = canLyDo && !text.trim()
  const clamp = canLyDo ? MAX_REASON_LENGTH : MAX_COMMENT_LENGTH

  function handleSubmit() {
    action.mutate(
      { kind, text: text.trim() },
      {
        onSuccess: () => {
          onOpenChange(false)
          setText('')
          setKind(initialKind)
        },
      },
    )
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng hộp" className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle className="pr-6">{task.entity_title || 'Phiếu chờ duyệt'}</DialogTitle>
          <DialogDescription>
            {ENTITY_LABELS[task.entity] ?? task.entity} ·{' '}
            {task.node_name || `Bước ${task.node_seq}`}
          </DialogDescription>
        </DialogHeader>

        {/*  Bối cảnh phiếu gom một hàng: người duyệt cần biết ai trình và hạn khi
             nào TRƯỚC khi ký, và cần một đường mở thẳng sang chứng từ để đọc. */}
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-md border bg-muted/40 px-3 py-2 text-sm">
          {/*  Loại chứng từ chưa có màn chi tiết ở v2 thì `entityLink` trả rỗng:
               hiện chữ thường chứ đừng dựng một cái link không đi đâu. */}
          {entityLink(task.entity, task.entity_id) ? (
            <Link
              to={entityLink(task.entity, task.entity_id)}
              className="flex items-center gap-1.5 font-medium text-primary hover:underline"
            >
              <ExternalLink className="size-3.5" />
              {task.entity_code || `#${task.entity_id}`}
            </Link>
          ) : (
            <span className="font-medium">{task.entity_code || `#${task.entity_id}`}</span>
          )}
          {task.started_by_name && (
            <span className="text-muted-foreground">{task.started_by_name} trình</span>
          )}
          {task.due_at && (
            <span
              className={cn(
                'flex items-center gap-1.5',
                task.is_overdue ? 'font-medium text-destructive' : 'text-muted-foreground',
              )}
            >
              <Clock className="size-3.5" />
              {task.is_overdue ? 'Quá hạn ' : 'Hạn '}
              {formatDate(task.due_at)}
            </span>
          )}
        </div>

        {/*  Bấm THAY người khác là việc khác hẳn bấm cho mình — nói ra trước khi
             họ bấm, vì nhật ký sẽ ghi cả hai tên và bản in sẽ đọc ra câu đó. */}
        {task.on_behalf_of_name && (
          <p className="flex items-start gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900">
            <UserCheck className="mt-0.5 size-4 shrink-0 text-amber-700" />
            <span>
              Bạn đang xử lý <b>thay {task.on_behalf_of_name}</b> theo ủy quyền. Nhật ký sẽ
              ghi cả hai tên.
            </span>
          </p>
        )}

        <RadioGroup
          value={kind}
          onValueChange={(giatri) => setKind(giatri as ApprovalActionKind)}
          //  `items-stretch` đè mặc định `items-center` của RadioGroup: trong
          //  lưới, căn giữa làm hai thẻ cùng hàng cao thấp lệch nhau khi một thẻ
          //  có câu hậu quả dài hơn.
          className="grid items-stretch gap-2 sm:grid-cols-2"
        >
          {cards.map((card) => (
            <TaskPicker key={card.kind} {...card} selectedKind={kind} />
          ))}
        </RadioGroup>

        <div className="space-y-2">
          <Label htmlFor="approval-comment">
            {canLyDo ? 'Lý do' : 'Ý kiến'}
            {canLyDo ? (
              <span className="text-destructive"> *</span>
            ) : (
              <span className="font-normal text-muted-foreground"> — không bắt buộc</span>
            )}
          </Label>
          <Textarea
            id="approval-comment"
            rows={3}
            //  Chặn ngay ở ô nhập, không để người ta gõ xong cả đoạn rồi mới
            //  biết là quá dài. Backend cũng chặn (`DAI_TOI_DA_LY_DO`) — trước
            //  24/08/2026 không nơi nào chặn nên một lý do dài quá cỡ cột đi
            //  thẳng xuống CSDL và trả về `500` trần.
            maxLength={canLyDo ? MAX_REASON_LENGTH : MAX_COMMENT_LENGTH}
            aria-invalid={missingReason || undefined}
            placeholder={
              canLyDo
                ? 'Nêu rõ cần sửa gì — thiếu câu này thì lần gửi sau y hệt lần trước.'
                : 'Điều bạn muốn người đọc dấu vết sau này biết.'
            }
            value={text}
            onChange={(event) => setText(event.target.value)}
          />
          {missingReason && (
            <p className="flex items-center gap-1.5 text-sm text-destructive">
              <AlertTriangle className="size-3.5" />
              Phải nêu lý do thì người nộp mới biết sửa gì.
            </p>
          )}
          {/*  Chỉ đếm khi đã gõ quá 4/5 hạn mức: hiện sẵn bộ đếm cho một ô mà
               99% lượt dùng chỉ gõ một dòng là bày ra thứ chẳng ai cần. */}
          {text.length > clamp * 0.8 && (
            <p className="text-right text-xs text-muted-foreground">
              {text.length}/{clamp} ký tự
            </p>
          )}
        </div>

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Đóng
          </Button>
          <Button
            type="button"
            variant={kind === 'reject' ? 'destructive' : 'default'}
            disabled={missingReason || action.isPending}
            onClick={handleSubmit}
          >
            {CONFIRM_LABELS[kind]}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

interface TaskPickerProps extends ActionCard {
  selectedKind: ApprovalActionKind
}

function TaskPicker({ kind, selectedKind, icon: Icon, title, consequence, destructive }: TaskPickerProps) {
  const select = kind === selectedKind
  return (
    <label
      className={cn(
        'flex cursor-pointer items-start gap-2.5 rounded-md border p-3 text-sm transition-colors',
        select && destructive && 'border-destructive bg-destructive/5',
        select && !destructive && 'border-primary bg-accent/40',
        !select && 'hover:bg-muted/50',
      )}
    >
      {/*  Chấm chọn của việc phá phiếu cũng phải đỏ. Primitive ghim cứng
           `bg-primary` cho chấm nên đổi màu từ đây, thay vì sửa tệp shadcn dùng
           chung cho cả app.
           ⚠️ Phải là `[&>span>span]` chứ KHÔNG phải `[&_span]`: cây của Radix là
           button > Indicator(span) > chấm(span), nên `[&_span]` tô luôn cả lớp
           Indicator — nó không có kích thước riêng nên phình ra kín cả ô vuông,
           thành một hình tròn đỏ đặc thay vì cái chấm. */}
      <RadioGroupItem
        value={kind}
        className={cn(
          'mt-0.5',
          destructive && 'data-[state=checked]:border-destructive [&>span>span]:bg-destructive',
        )}
      />
      <span className="min-w-0 flex-1">
        <span className={cn('flex items-center gap-2 font-medium', destructive && 'text-destructive')}>
          <Icon className="size-4" />
          {title}
        </span>
        <span className="mt-0.5 block text-muted-foreground">{consequence}</span>
      </span>
    </label>
  )
}
