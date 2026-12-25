import { useRef, useState } from 'react'

import { assistantApi } from '../api/assistant-api'
import { toStockCardError } from '../components/stock-proposal-parts'
import type { ConfirmProductDraftResult, ProductBatchRow } from '../types/assistant'
import { recallProposalResult, rememberProposalResult } from '../utils/proposal-results'

const NETWORK_ERROR = 'Mất kết nối. Bấm Tạo lại, mã đã tạo không bị tạo hai lần.'

export interface BatchRowError {
  message: string
  /** Máy chủ đã từ chối: mã ký này không dùng lại được. */
  dead: boolean
}

function recallCreated(rows: ProductBatchRow[]): Record<number, ConfirmProductDraftResult> {
  const created: Record<number, ConfirmProductDraftResult> = {}
  for (const row of rows) {
    const result = row.confirm_token ? recallProposalResult<ConfirmProductDraftResult>(row.confirm_token) : null
    if (result) created[row.line] = result
  }
  return created
}

/**
 * Tạo lần lượt các dòng được tick của bảng nhiều mã (duoc-CR-904).
 *
 * Mỗi dòng một mã ký dùng một lần nên hỏng giữa chừng vẫn giữ phần đã tạo, bấm lại chỉ làm phần còn thiếu. Một dòng bị từ chối
 * thì làm tiếp dòng sau; mất mạng thì dừng hẳn, khỏi gọi hỏng cả loạt.
 */
export function useProductBatchConfirm(rows: ProductBatchRow[]) {
  const busy = useRef(false)
  const [created, setCreated] = useState(() => recallCreated(rows))
  const [errors, setErrors] = useState<Record<number, BatchRowError>>({})
  const [progress, setProgress] = useState<{ done: number; total: number } | null>(null)

  const createRows = async (chosen: ProductBatchRow[]) => {
    if (busy.current || chosen.length === 0) return
    busy.current = true
    setErrors((old) => Object.fromEntries(Object.entries(old).filter(([, error]) => error.dead)))
    try {
      for (const [index, row] of chosen.entries()) {
        setProgress({ done: index, total: chosen.length })
        try {
          const result = await assistantApi.confirmProductDraft(row.confirm_token)
          rememberProposalResult(row.confirm_token, result)
          setCreated((old) => ({ ...old, [row.line]: result }))
        } catch (err) {
          const { message, status } = toStockCardError(err)
          setErrors((old) => ({
            ...old,
            [row.line]: status == null ? { message: NETWORK_ERROR, dead: false } : { message, dead: true },
          }))
          if (status == null) break
        }
      }
    } finally {
      busy.current = false
      setProgress(null)
    }
  }

  return { created, errors, progress, createRows }
}
