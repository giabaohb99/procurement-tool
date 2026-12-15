import { useRef, useState } from 'react'

import type { BomDetail } from '../types/bom'
import { type BomDraft, areLinesChanged, buildLinesPayload, diffHeader } from '../utils/bom-draft'
import { useBomMutations } from './use-bom-mutations'
import { canSaveBomLines, MissingLinesSignatureError, useSaveBomLines } from './use-save-bom-lines'

export type BomSaveOutcome =
  | { kind: 'nothing' }
  /** `header` / `lines` là chi tiết máy chủ trả sau từng lượt đã THÀNH CÔNG (nơi gọi nâng mốc gốc theo đó). */
  | { kind: 'saved'; header: BomDetail | null; lines: BomDetail | null }
  | { kind: 'error'; stage: 'header' | 'lines'; error: unknown; header: BomDetail | null }

/**
 * Lưu bản nháp HAI LƯỢT (duoc-CR-824, quyết 3, phase 02 mục 4.10, 4.11): `PATCH` chỉ ô đầu phiếu đổi, rồi `PUT .../lines` cả bộ kèm chữ ký lúc mở.
 * Không có gì đổi thì không gọi. Lượt hai lỗi thì trả `error` kèm `header` đã lưu để nơi gọi báo *Đã lưu đầu phiếu, dòng chưa lưu* và GIỮ dòng.
 * Khóa bấm đúp bằng `useRef` (đổi ngay trong nhịp, `isPending` thì chưa kịp).
 */
export function useBomSave() {
  const running = useRef(false)
  //  Cờ `busy` bao CẢ HAI lượt: hai mutation riêng thì `isPending` chớp về false giữa PATCH và PUT, đủ để ô mở khóa và nhận chữ (rà mã N1).
  const [busy, setBusy] = useState(false)
  const { updateHeader } = useBomMutations()
  const saveLines = useSaveBomLines()

  async function save(bom: Pick<BomDetail, 'id'>, base: BomDraft, current: BomDraft, baseSignature: string | undefined): Promise<BomSaveOutcome | null> {
    if (running.current) return null
    running.current = true
    setBusy(true)
    try {
      const patch = diffHeader(base.header, current.header)
      const headerChanged = Object.keys(patch).length > 0
      const linesChanged = areLinesChanged(base.lines, current.lines)
      if (!headerChanged && !linesChanged) return { kind: 'nothing' }
      if (linesChanged && !canSaveBomLines({ lines_signature: baseSignature })) {
        return { kind: 'error', stage: 'lines', error: new MissingLinesSignatureError(), header: null }
      }
      let header: BomDetail | null = null
      if (headerChanged) {
        try {
          header = await updateHeader.mutateAsync({ id: bom.id, patch })
        } catch (error) {
          return { kind: 'error', stage: 'header', error, header: null }
        }
      }
      if (!linesChanged) return { kind: 'saved', header, lines: null }
      try {
        const lines = await saveLines.mutateAsync({ bom: { id: bom.id, lines_signature: baseSignature }, items: buildLinesPayload(current.lines) })
        return { kind: 'saved', header, lines }
      } catch (error) {
        return { kind: 'error', stage: 'lines', error, header }
      }
    } finally {
      running.current = false
      setBusy(false)
    }
  }

  return { save, saving: busy }
}
