import { useQuery } from '@tanstack/react-query';
import { api } from '../../core/lib/api';
import type { LogEvent } from '../../types/siem';
import { QUERY_KEYS } from '../queryKeys';

export interface LogQueryParams {
  source_type?: string;
  event_type?: string;
  severity?: string;
  source_ip?: string;
  username?: string;
  limit?: number;
}

export function useLogs(params?: LogQueryParams) {
  return useQuery<LogEvent[]>({
    queryKey: [QUERY_KEYS.LOGS, params],
    queryFn: () => api.get('/logs', { params }).then((r) => r.data),
  });
}
