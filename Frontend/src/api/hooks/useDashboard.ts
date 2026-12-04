// src/api/hooks/useDashboard.ts
import { useQuery } from '@tanstack/react-query';
import { api } from '../../core/lib/api';
import type { LogEvent, TimelineBucket } from '../../types/siem';
import { QUERY_KEYS } from '../queryKeys';

export function useTimeline(hours: number = 24, bucket_minutes: number = 15) {
  return useQuery<TimelineBucket[]>({
    queryKey: [QUERY_KEYS.TIMELINE, hours, bucket_minutes],
    queryFn: () =>
      api
        .get('/dashboard/timeline', { params: { hours, bucket_minutes } })
        .then((r) => r.data),
    refetchInterval: 30_000,
  });
}

export function useDashboardSummary() {
  return useQuery({
    queryKey: [QUERY_KEYS.SUMMARY],
    queryFn: () => api.get('/dashboard/summary').then((r) => r.data),
    refetchInterval: 15_000,
  });
}

export function usePivot(field: string, value: string, enabled: boolean = true) {
  return useQuery<LogEvent[]>({
    queryKey: [QUERY_KEYS.PIVOT, field, value],
    queryFn: () =>
      api
        .get('/dashboard/pivot', { params: { field, value } })
        .then((r) => r.data),
    enabled: enabled && Boolean(field && value),
  });
}
