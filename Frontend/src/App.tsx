import {
  MutationCache,
  QueryCache,
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query';
import { useEventStream } from './api/hooks/useEventStream';
import { ApiError } from './core/lib/api';
import { useAuthStore } from './core/stores/auth.store';

function handleGlobalApiError(error: unknown) {
  if (!(error instanceof ApiError)) return;

  if (error.status === 401) {
    useAuthStore.getState().logout();
    return;
  }

  // Replace console.error with your toast library (e.g., toast.error(...))
  if (error.status === 403) {
    console.error('Insufficient permissions:', error.message);
  } else if (error.status === 422) {
    console.error('Validation error:', error.message);
  } else {
    console.error(`[${error.error}] ${error.message}`);
  }
}

const queryClient = new QueryClient({
  queryCache: new QueryCache({
    onError: handleGlobalApiError,
  }),
  mutationCache: new MutationCache({
    onError: handleGlobalApiError,
  }),
  defaultOptions: {
    queries: {
      staleTime: 10_000,
      refetchOnWindowFocus: false,
    },
  },
});

function StreamManager() {
  const token = useAuthStore((s) => s.token);
  const isAuthenticated = Boolean(token);

  useEventStream('logs', isAuthenticated);
  useEventStream('alerts', isAuthenticated);

  return null;
}

export function App({ children }: { children: React.ReactNode }) {
  return (
    <QueryClientProvider client={queryClient}>
      <StreamManager />
      {children}
    </QueryClientProvider>
  );
}

export default App;
