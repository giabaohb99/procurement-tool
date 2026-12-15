import { useCallback, useMemo, useRef, useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { confirm } from '@/shared/ui/confirm-dialog'
import { askReopenAfterStaleDraft } from '../components/bom-stale-draft-prompt'
import type { BomDetail } from '../types/bom'
import {
  type BomDraft, type BomDraftHeader, type BomDraftLine, MAX_BOM_LINES, buildStarterLines, draftFromBom, emptyLine, headerFromBom,
  isDraftDirty, keptLines, lineFromServer,
} from '../utils/bom-draft'
import { locateServerErrorLine, validateBomDraft } from '../utils/bom-draft-validation'
import { getStaleDraftMessage } from '../utils/bom-stale-draft'
import { useBomSave } from './use-bom-save'

export interface BomSaveProblem {
  message: string
  /** 409 *Đang có người khác lưu*: cho nút *Thử lại* gửi lại đúng tải. */
  busy: boolean
  uid: string | null
}

interface EditorState {
  draft: BomDraft
  base: BomDraft
  signature: string | undefined
}

function stateFromBom(bom: BomDetail): EditorState {
  const draft = draftFromBom(bom)
  return { draft, base: { header: draft.header, lines: bom.lines.map(lineFromServer) }, signature: bom.lines_signature }
}

/**
 * Trạng thái và thao tác của biểu mẫu sửa bản định mức (duoc-CR-824, phase 02 mục 4). State CHỈ khởi từ `bom` một lần (nơi gọi đặt
 * `key` theo `bom.id` và theo lượt vào chế độ sửa): dữ liệu truy vấn đổi tham chiếu KHÔNG đụng vào bản đang gõ. Hai mốc gốc (đầu phiếu, dòng)
 * cùng chữ ký giữ riêng và chỉ được nâng sau lượt lưu thành công tương ứng.
 */
export function useBomEditor(bom: BomDetail, reload: () => Promise<BomDetail | undefined>) {
  const [state, setRendered] = useState<EditorState>(() => stateFromBom(bom))
  //  Bản THẬT nằm ở `latest` (đổi ngay trong nhịp gõ); `state` là bản đã vẽ. `submit` đọc `latest`, nên bấm Lưu ngay sau phím cuối vẫn gửi đủ chữ vừa gõ.
  //  ⚠️ KHÔNG bọc `setRendered` trong `startTransition`: ô chữ nối thẳng vào state, hoãn state thì React trả ô về chữ cũ giữa hai phím và nuốt chữ.
  const latest = useRef(state)
  const setState = useCallback((update: (s: EditorState) => EditorState) => {
    const next = update(latest.current)
    latest.current = next
    setRendered(next)
  }, [])
  const [showIssues, setShowIssues] = useState(false)
  const [problem, setProblem] = useState<BomSaveProblem | null>(null)
  const [openUid, setOpenUid] = useState<string | null>(null)
  //  Ô số đang chứa chữ sai (B1): ô sai không đẩy giá trị lên bản nháp, nên phải biết riêng để chặn Lưu.
  const invalidKeys = useRef(new Set<string>())
  const [invalidCount, setInvalidCount] = useState(0)
  //  Tăng khi bản nháp bị thay hẳn (Hủy thay đổi, Mở lại bản mới): nơi gọi dùng làm `key` để mọi ô nhập bỏ chữ sai đang gõ dở.
  const [epoch, setEpoch] = useState(0)
  const { save, saving } = useBomSave()
  const { draft } = state
  const base = state.base

  const dirty = useMemo(() => isDraftDirty(base, draft), [base, draft])
  const issues = useMemo(() => validateBomDraft(draft), [draft])
  const positions = useMemo(() => new Map(keptLines(draft.lines).map((l, i) => [l.uid, i + 1] as const)), [draft.lines])
  const issuesByUid = useMemo(() => {
    const map = new Map<string, string[]>()
    if (showIssues) for (const i of issues) if (i.uid) map.set(i.uid, [...(map.get(i.uid) ?? []), i.message])
    if (problem?.uid) map.set(problem.uid, [...(map.get(problem.uid) ?? []), problem.message])
    return map
  }, [issues, showIssues, problem])

  const markInvalid = useCallback((key: string, invalid: boolean) => {
    const keys = invalidKeys.current
    if (invalid === keys.has(key)) return
    if (invalid) keys.add(key)
    else keys.delete(key)
    setInvalidCount(keys.size)
  }, [])
  const focusFirstInvalid = () => document.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus()

  const changeHeader = useCallback((patch: Partial<BomDraftHeader>) => setState((s) => ({ ...s, draft: { ...s.draft, header: { ...s.draft.header, ...patch } } })), [setState])
  const changeLine = useCallback(
    (uid: string, patch: Partial<BomDraftLine>) =>
      setState((s) => ({ ...s, draft: { ...s.draft, lines: s.draft.lines.map((l) => (l.uid === uid ? { ...l, ...patch } : l)) } })),
    [setState],
  )
  const setLines = (fn: (lines: BomDraftLine[]) => BomDraftLine[]) => setState((s) => ({ ...s, draft: { ...s.draft, lines: fn(s.draft.lines) } }))
  const addLine = () => {
    if (keptLines(draft.lines).length >= MAX_BOM_LINES) return
    const line = emptyLine()
    setLines((lines) => [...lines, line])
    setOpenUid(line.uid)
  }
  const removeLine = (uid: string) => setLines((lines) => lines.filter((l) => l.uid !== uid))
  const moveLine = (uid: string, delta: -1 | 1) =>
    setLines((lines) => {
      const i = lines.findIndex((l) => l.uid === uid)
      const j = i + delta
      if (i < 0 || j < 0 || j >= lines.length) return lines
      const next = lines.slice()
      ;[next[i], next[j]] = [next[j], next[i]]
      return next
    })

  const reopen = useCallback(async () => {
    const fresh = await reload()
    //  Không tải được bản mới (mất mạng) thì GIỮ nguyên bản đang gõ và lỗi cũ: không coi bộ nhớ đệm cũ là bản mới (rà mã N2).
    if (!fresh) return
    setState(() => stateFromBom(fresh))
    setEpoch((n) => n + 1)
    setProblem(null)
    setShowIssues(false)
  }, [reload, setState])

  const discard = async () => {
    if (!isDraftDirty(latest.current.base, latest.current.draft) || !(await confirm({ title: 'Hủy thay đổi', message: 'Bỏ mọi thay đổi chưa lưu và về bản đã lưu?', confirmLabel: 'Bỏ thay đổi', cancelLabel: 'Ở lại' }))) return
    setState((s) => ({ ...s, draft: { header: s.base.header, lines: s.base.lines.length > 0 ? s.base.lines : buildStarterLines() } }))
    setEpoch((n) => n + 1)
    setProblem(null)
    setShowIssues(false)
  }

  const submit = async () => {
    setShowIssues(true)
    if (invalidKeys.current.size > 0) {
      focusFirstInvalid()
      toast.error(`Còn ${invalidKeys.current.size} ô nhập sai, hãy sửa trước khi lưu`)
      return
    }
    const current = latest.current
    const found = validateBomDraft(current.draft)
    if (found.length > 0) {
      const first = found.find((i) => i.uid)?.uid
      if (first) setTimeout(() => document.querySelector(`[data-bom-line="${first}"]`)?.scrollIntoView?.({ block: 'center' }), 0)
      toast.error(found[0].message)
      return
    }
    const outcome = await save(bom, current.base, current.draft, current.signature)
    if (outcome === null) return
    if (outcome.kind === 'nothing') return void toast.info('Không có thay đổi để lưu')
    if (outcome.kind === 'saved') {
      setState((s) => {
        const linesDetail = outcome.lines
        const serverLines = linesDetail ? linesDetail.lines.map(lineFromServer) : null
        const baseHeader = outcome.header ? headerFromBom(outcome.header) : s.base.header
        //  Chỉ thay bản đang gõ bằng bản máy chủ khi người dùng CHƯA gõ thêm gì từ lúc gửi (so tham chiếu); không thì chỉ nâng mốc gốc
        //  để cờ *chưa lưu* báo đúng phần gõ thêm, không ghi đè chữ vừa gõ (rà mã N1, N6).
        const linesUntouched = s.draft.lines === current.draft.lines
        const headerUntouched = s.draft.header === current.draft.header
        return {
          signature: linesDetail ? linesDetail.lines_signature : s.signature,
          base: { header: baseHeader, lines: serverLines ?? s.base.lines },
          draft: {
            header: outcome.header && headerUntouched ? baseHeader : s.draft.header,
            lines: serverLines && linesUntouched ? serverLines : s.draft.lines,
          },
        }
      })
      setProblem(null)
      setShowIssues(false)
      return void toast.success('Đã lưu')
    }
    if (outcome.header) setState((s) => ({ ...s, base: { ...s.base, header: headerFromBom(outcome.header as BomDetail) } }))
    const stale = getStaleDraftMessage(outcome.error)
    if (stale) {
      setProblem({ message: stale, busy: false, uid: null })
      if (await askReopenAfterStaleDraft(stale)) await reopen()
      return
    }
    const status = (outcome.error as { response?: { status?: number } } | null)?.response?.status
    const prefix = outcome.header ? 'Đã lưu đầu phiếu, dòng chưa lưu. ' : ''
    setProblem({
      message: prefix + extractErrorMessage(outcome.error),
      busy: status === 409,
      uid: outcome.stage === 'lines' ? locateServerErrorLine(outcome.error, current.draft.lines) : null,
    })
  }

  return {
    draft, dirty, saving, invalidCount, epoch, markInvalid, focusFirstInvalid, issues, showIssues, issuesByUid, positions, problem, openUid, setOpenUid,
    changeHeader, changeLine, addLine, removeLine, moveLine, discard, submit, reopen,
  }
}
