import { useCallback, useRef, useState } from 'react'
import { keepPreviousData, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { queryKeys } from '@/shared/constants/query-keys'
import type { ListParams } from '@/shared/types/api'
import { finishedStockApi } from '../api/finished-stock-api'

export function useFinishedLots(params: ListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.inventory.finishedLots(params),
    queryFn: () => finishedStockApi.listLots(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useFinishedSummary(params: ListParams, enabled = true) {
  return useQuery({
    queryKey: queryKeys.inventory.finishedSummary(params),
    queryFn: () => finishedStockApi.listSummary(params),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useUnassignedFinished(enabled = true) {
  return useQuery({
    queryKey: queryKeys.inventory.unassignedFinished(),
    queryFn: finishedStockApi.listUnassigned,
    enabled,
  })
}

export function useFinishedLotPickOptions() {
  return useQuery({
    queryKey: queryKeys.inventory.finishedLotPickOptions(),
    queryFn: finishedStockApi.pickOptions,
    staleTime: 5 * 60_000,
  })
}

export function useFinishedLot(id: number) {
  return useQuery({
    queryKey: queryKeys.inventory.finishedLot(id),
    queryFn: () => finishedStockApi.getLot(id),
    enabled: id > 0,
  })
}

export function useStockPlans(params: ListParams) {
  return useQuery({
    queryKey: queryKeys.inventory.stockPlans(params),
    queryFn: () => finishedStockApi.listPlans(params),
    placeholderData: keepPreviousData,
  })
}

export function useStockPlan(id: number) {
  return useQuery({
    queryKey: queryKeys.inventory.stockPlan(id),
    queryFn: () => finishedStockApi.getPlan(id),
    enabled: id > 0,
  })
}

/** Các lô / kho điều phối chọn thay được — chỉ hỏi khi hộp Đổi lô đang mở. */
export function useStockPlanOptions(id: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.inventory.stockPlanOptions(id),
    queryFn: () => finishedStockApi.listPlanOptions(id),
    enabled: enabled && id > 0,
  })
}

/**
 * Chạy MỘT thao tác ghi của tồn thành phẩm: chặn bấm đúp bằng `useRef`, xong thì nạp lại nhánh Kho, đơn hàng CRM (số đang giữ,
 * đã giao đổi theo) và khối Lịch sử. Câu lỗi của máy chủ đã được lớp gọi API báo nên lỗi trả `undefined`.
 */
export function useFinishedStockAction() {
  const qc = useQueryClient()
  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  const run = useCallback(
    async <T>(call: () => Promise<T>, done: string): Promise<T | undefined> => {
      if (busyRef.current) return undefined
      busyRef.current = true
      setBusy(true)
      try {
        const result = await call()
        void qc.invalidateQueries({ queryKey: queryKeys.inventory.all })
        void qc.invalidateQueries({ queryKey: queryKeys.crm.all })
        void qc.invalidateQueries({ queryKey: ['audit-logs'] })
        toast.success(done)
        return result
      } catch {
        return undefined
      } finally {
        busyRef.current = false
        setBusy(false)
      }
    },
    [qc],
  )
  return { run, busy }
}
