import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '../../core/lib/api';
import { QUERY_KEYS } from '../queryKeys';

export interface CorrelationRule {
  id: string;
  name: string;
  description: string;
  enabled: boolean;
  severity: 'low' | 'medium' | 'high' | 'critical';
  rule_type: 'threshold' | 'sequence' | 'aggregation';
  source_type?: string;
  event_type?: string;
  conditions: Record<string, unknown>;
}

export function useRules() {
  return useQuery<CorrelationRule[]>({
    queryKey: [QUERY_KEYS.RULES],
    queryFn: () => api.get('/rules').then((r) => r.data),
  });
}

export function useCreateRule() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: Omit<CorrelationRule, 'id'>) =>
      api.post('/rules', payload).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.RULES] });
    },
  });
}

export function useToggleRule() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, enabled }: { id: string; enabled: boolean }) =>
      api.patch(`/rules/${id}`, { enabled }).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.RULES] });
    },
  });
}
