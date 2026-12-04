import { useMutation, useQuery } from '@tanstack/react-query';
import { api } from '../../core/lib/api';
import { useAuthStore } from '../../core/stores/auth.store';
import type { User } from '../../types/siem';
import { QUERY_KEYS } from '../queryKeys';

interface LoginCredentials {
  username: string;
  password: string;
}

interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export function useLogin() {
  const login = useAuthStore((s) => s.login);

  return useMutation({
    mutationFn: (credentials: LoginCredentials) =>
      api.post<LoginResponse>('/auth/login', credentials).then((r) => r.data),
    onSuccess: (data) => {
      login(data.access_token, data.user);
    },
  });
}

export function useCurrentUser() {
  const token = useAuthStore((s) => s.token);

  return useQuery<User>({
    queryKey: [QUERY_KEYS.AUTH_ME],
    queryFn: () => api.get('/auth/me').then((r) => r.data),
    enabled: Boolean(token),
    retry: false,
  });
}
