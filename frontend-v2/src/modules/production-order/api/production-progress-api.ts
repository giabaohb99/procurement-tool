import { apiGet, downloadFile } from '@/core/api'
import type {
  ProductionProgressFilters,
  ProductionProgressList,
  ProductionProgressParams,
} from '../types/production-progress'
import { isMock } from './data-source'
import * as mock from './production-progress-mock'

const URL = '/api/production-progress'

/** Tiến độ sản xuất, `hop-dong-api.md` mục 7.4. */
export const productionProgressApi = {
  list: (params: ProductionProgressParams) =>
    isMock('progress') ? mock.listProgress(params) : apiGet<ProductionProgressList>(URL, { params }),

  export: (filters: ProductionProgressFilters) =>
    isMock('progress') ? mock.exportProgress() : downloadFile(`${URL}/export`, 'tien-do-san-xuat.xlsx', { ...filters }),
}
