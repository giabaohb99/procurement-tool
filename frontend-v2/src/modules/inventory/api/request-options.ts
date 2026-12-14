import type { AxiosRequestConfig } from 'axios'

/** Gọi API không bật toast lỗi chung: màn tự đọc lỗi và bày câu của máy chủ tại chỗ (dùng chung cả phân hệ Kho). */
export const SILENT: AxiosRequestConfig = { _silent: true } as AxiosRequestConfig
