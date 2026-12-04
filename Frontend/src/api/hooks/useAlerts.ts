// src/api/hooks/useAlerts.ts
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '../../core/lib/api';
import type { Alert } from '../../types/siem';
import { QUERY_KEYS } from '../queryKeys';

export interface AlertQueryParams {
  status?: string;
  severity?: string;
  limit?: number;
}

export function useAlerts(params?: AlertQueryParams) {
  return useQuery<Alert[]>({
    queryKey: [QUERY_KEYS.ALERTS, params],
    queryFn: () => api.get('/alerts', { params }).then((r) => r.data),
  });
}

export function useUpdateAlertStatus() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, status }: { id: string; status: Alert['status'] }) =>
      api.patch(`/alerts/${id}/status`, { status }).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.ALERTS] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.SUMMARY] });
    },
  });
}
