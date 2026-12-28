import {
  closestCenter,
  DndContext,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  type DragEndEvent,
} from '@dnd-kit/core'
import {
  arrayMove,
  SortableContext,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
} from '@dnd-kit/sortable'
import { Plus, Search } from 'lucide-react'
import { useState } from 'react'

import { PermissionGate } from '@/core/authorization/permission-gate'
import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { useCreateRole, useSaveRoleOrder } from '@/modules/hr/hooks/use-roles'
import type { PermissionOption, Role } from '@/modules/hr/types/role'
import { summarizeRoleModules } from '../utils/role-module-summary'
import { RoleListItem } from './role-list-item'
import { RoleSourceLimitField } from './role-source-limit-field'

/** Trần mô tả khớp cột `tab_role.description` (`String(255)`). */
const MAX_DESCRIPTION_LENGTH = 255
const EMPTY_DRAFT = { code: '', name: '', description: '', sourceLimit: '' }

interface RoleSidePanelProps {
  roles: Role[]
  selectedId: number | null
  onSelect: (roleId: number) => void
  /** Nguồn hợp lệ của ô Phạm vi công nợ và thanh toán (roles/meta); máy chủ cũ chưa trả thì ô dùng dự phòng. */
  sourceLimitChoices?: PermissionOption[]
}

/**
 * Cột trái màn Phân quyền: tìm, chọn, tạo và xếp thứ tự vai trò. Mỗi dòng in
 * tên + mô tả + số người + chip phân hệ (bao-CR-428) để không phải bấm vào từng
 * vai trò mới biết nó là gì.
 */
export function RoleSidePanel({ roles, selectedId, onSelect, sourceLimitChoices }: RoleSidePanelProps) {
  const [keyword, setKeyword] = useState('')
  const [isAdding, setAdding] = useState(false)
  const [draft, setDraft] = useState(EMPTY_DRAFT)
  //  Thứ tự đang hiện trên màn, đặt ngay lúc thả. Chờ máy chủ trả rồi mới vẽ lại
  //  thì dòng vừa kéo nhảy về chỗ cũ chừng nửa giây — nhìn như thao tác trượt.
  //  `null` = chưa kéo lần nào, cứ theo thứ tự máy chủ trả.
  const [thuTuTamThoi, setThuTuTamThoi] = useState<number[] | null>(null)

  const { can } = usePermission()
  const canWrite = can('role', 'write')
  const createRole = useCreateRole()
  const saveOrder = useSaveRoleOrder()

  const sensors = useSensors(
    //  Phải kéo đi 6px mới tính là kéo, nếu không mỗi cú bấm chọn vai trò đều bị
    //  nuốt thành một thao tác kéo dài 0 pixel (cùng lý do với `flow-canvas`).
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  )

  const sorted = applyPendingOrder(roles, thuTuTamThoi)
  //  Chip phân hệ suy từ ô đã tick — tính trên CẢ danh sách một lượt (mốc "ô
  //  nền chung" cần nhìn mọi vai trò), rồi tra theo id cho từng dòng.
  const modulesByRole = summarizeRoleModules(roles)

  //  Tìm theo cả câu mô tả: gõ "công nợ" ra được vai trò kế toán dù tên nó không
  //  có chữ đó.
  const visible = sorted.filter(
    (role) =>
      !keyword ||
      `${role.name} ${role.code} ${role.description}`
        .toLowerCase()
        .includes(keyword.toLowerCase()),
  )

  //  ĐANG LỌC THÌ KHÔNG CHO KÉO. Trên danh sách đã lọc, "thả dòng A xuống dưới
  //  dòng B" không nói được gì về những dòng đang bị ẩn nằm giữa hai dòng đó —
  //  lưu xuống là thứ tự thật khác hẳn thứ người dùng vừa nhìn thấy.
  const isFiltering = keyword.trim().length > 0
  const canDrag = canWrite && !isFiltering

  function onDragEnd(event: DragEndEvent) {
    const { active, over } = event
    if (!over || active.id === over.id) return

    const ids = sorted.map((role) => role.id)
    const tu = ids.indexOf(Number(active.id))
    const den = ids.indexOf(Number(over.id))
    if (tu < 0 || den < 0) return

    const latest = arrayMove(ids, tu, den)
    setThuTuTamThoi(latest)
    saveOrder.mutate(latest)
  }

  async function submitNewRole() {
    const code = draft.code.trim()
    if (!code) return
    const created = await createRole.mutateAsync({
      code,
      name: draft.name.trim() || code,
      description: draft.description.trim(),
      //  Chỉ gửi khi đã chọn giới hạn; "Tất cả" (rỗng) thì không gửi, máy chủ mặc định không giới hạn.
      ...(draft.sourceLimit ? { source_limit: draft.sourceLimit } : {}),
    })
    setAdding(false)
    setDraft(EMPTY_DRAFT)
    onSelect(created.id)
  }

  return (
    // KHÔNG dùng `h-fit`: nó tự tách khỏi `align-items: stretch` của lưới, nên cột
    // trái đứng yên ở chiều cao nội dung còn thẻ ma trận bên phải cao/thấp theo vai
    // trò đang chọn -> hai thẻ lệch nhau. Bỏ đi để cả hai giãn bằng chiều cao hàng.
    <Card className="gap-3 p-4">
      <div className="flex items-center justify-between">
        <p className="text-sm font-semibold text-navy">Vai trò</p>
        <PermissionGate entity="role" action="create">
          <Button size="sm" variant="outline" onClick={() => setAdding((v) => !v)}>
            <Plus />
            Thêm
          </Button>
        </PermissionGate>
      </div>

      {isAdding && (
        <div className="space-y-2 rounded-lg border border-dashed p-3">
          <Input
            placeholder="Mã (vd pur_staff)"
            value={draft.code}
            onChange={(e) => setDraft({ ...draft, code: e.target.value })}
          />
          <Input
            placeholder="Tên vai trò"
            value={draft.name}
            onChange={(e) => setDraft({ ...draft, name: e.target.value })}
          />
          {/*  Hỏi mô tả ngay lúc tạo: để trống thì dòng vai trò ở cột trái chỉ
               có mỗi cái tên, đúng thứ bao-CR-428 đang sửa. */}
          <Input
            placeholder="Mô tả ngắn: vai trò này lo việc gì"
            maxLength={MAX_DESCRIPTION_LENGTH}
            value={draft.description}
            onChange={(e) => setDraft({ ...draft, description: e.target.value })}
          />
          {/*  ERP không có nút chép vai: lập vai Sản xuất mới dễ quên giới hạn, nên hỏi ngay lúc tạo (A1, 28/12). */}
          <RoleSourceLimitField
            id="new-role-source-limit"
            value={draft.sourceLimit}
            choices={sourceLimitChoices}
            readOnly={false}
            confirmWiden={false}
            onChange={(next) => setDraft({ ...draft, sourceLimit: next })}
          />
          <div className="flex gap-2">
            <Button
              size="sm"
              onClick={submitNewRole}
              disabled={createRole.isPending || !draft.code.trim()}
            >
              Tạo
            </Button>
            <Button size="sm" variant="ghost" onClick={() => setAdding(false)}>
              Hủy
            </Button>
          </div>
        </div>
      )}

      <div className="relative">
        <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          className="pl-9"
          placeholder="Tìm vai trò…"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
        />
      </div>

      {/*  `flex-1 min-h-0`: danh sách GIÃN đầy chiều cao còn lại của thẻ (thẻ đã cao
           bằng thẻ ma trận bên phải nhờ lưới stretch), cuộn bên trong — không chờ
           chọn vai trò mới giãn. `max-h-[60dvh]` vừa là TRẦN theo khung nhìn (thẻ không
           vượt quá màn hình), vừa CHẶN cột trái tự bơm cao khi CHƯA chọn vai trò (lúc
           đó thẻ ma trận rất thấp, không có gì ghì chiều cao hàng lại). */}
      <div className="max-h-[60dvh] min-h-0 flex-1 space-y-1 overflow-y-auto">
        {visible.length === 0 && (
          <p className="py-4 text-center text-sm text-muted-foreground">
            Không có vai trò nào khớp.
          </p>
        )}

        <DndContext
          sensors={sensors}
          collisionDetection={closestCenter}
          onDragEnd={onDragEnd}
        >
          <SortableContext
            items={visible.map((role) => role.id)}
            strategy={verticalListSortingStrategy}
          >
            {visible.map((role, index) => (
              <RoleListItem
                key={role.id}
                role={role}
                selected={role.id === selectedId}
                onSelect={onSelect}
                canDrag={canDrag}
                modules={modulesByRole.get(role.id) ?? []}
                striped={index % 2 === 1}
              />
            ))}
          </SortableContext>
        </DndContext>
      </div>

      {/*  Nói ra vì sao tay cầm kéo biến mất khi đang gõ tìm — không nói thì
           người dùng tưởng chức năng hỏng. */}
      {canWrite && isFiltering && (
        <p className="text-xs text-muted-foreground">
          Xóa từ khóa tìm để kéo đổi thứ tự.
        </p>
      )}
    </Card>
  )
}

/**
 * Áp thứ tự vừa kéo lên danh sách máy chủ trả về.
 *
 * Vai trò KHÔNG có trong dãy tạm (ai đó vừa tạo thêm ở tab khác) được đẩy xuống
 * cuối chứ không bị bỏ rơi — mất một dòng khỏi cột trái là mất luôn đường vào
 * ma trận quyền của nó.
 */
function applyPendingOrder(roles: Role[], thuTu: number[] | null): Role[] {
  if (!thuTu) return roles
  const position = new Map(thuTu.map((id, index) => [id, index]))
  return [...roles].sort(
    (a, b) => (position.get(a.id) ?? Number.MAX_SAFE_INTEGER) - (position.get(b.id) ?? Number.MAX_SAFE_INTEGER),
  )
}
