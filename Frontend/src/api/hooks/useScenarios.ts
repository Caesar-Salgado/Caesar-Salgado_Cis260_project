import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '../../core/lib/api';
import { QUERY_KEYS } from '../queryKeys';

export interface PlaybookMeta {
  name: string;
  title: string;
  description: string;
  mitre_techniques: string[];
  step_count: number;
}

export interface ScenarioRun {
  id: string;
  playbook_name: string;
  title: string;
  status: 'pending' | 'running' | 'completed' | 'cancelled' | 'failed';
  total_steps: number;
  completed_steps: number;
  error?: string;
  started_by?: string;
  started_at: string;
  finished_at?: string;
}

export function usePlaybooks() {
  return useQuery<{ playbooks: PlaybookMeta[] }>({
    queryKey: [QUERY_KEYS.SCENARIOS],
    queryFn: () => api.get('/scenarios/playbooks').then((r) => r.data),
  });
}

export function useScenarioRuns() {
  return useQuery<{ runs: ScenarioRun[] }>({
    queryKey: [QUERY_KEYS.SCENARIO_RUNS],
    queryFn: () => api.get('/scenarios/runs').then((r) => r.data),
    refetchInterval: 2000, // Poll active run progress every 2 seconds
  });
}

export function useStartScenario() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (playbook_name: string) =>
      api.post('/scenarios/start', { playbook_name }).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.SCENARIO_RUNS] });
    },
  });
}

export function useCancelScenario() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (runId: string) =>
      api.post(`/scenarios/runs/${runId}/cancel`).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.SCENARIO_RUNS] });
    },
  });
}
