import {
  MutationCache,
  QueryCache,
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { useEventStream } from './api/hooks/useEventStream';
import { Layout } from './components/Layout';
import { ApiError } from './core/lib/api';
import { useAuthStore } from './core/stores/auth.store';
import { DashboardPage } from './pages/DashboardPage';
import { LoginPage } from './pages/LoginPage';
import { LogsPage } from './pages/LogsPage';
import { RulesPage } from './pages/RulesPage';
import { ScenariosPage } from './pages/ScenariosPage';

function handleGlobalApiError(error: unknown) {
  if (!(error instanceof ApiError)) return;
  if (error.status === 401) {
    useAuthStore.getState().logout();
  }
}

const queryClient = new QueryClient({
  queryCache: new QueryCache({ onError: handleGlobalApiError }),
  mutationCache: new MutationCache({ onError: handleGlobalApiError }),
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

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const token = useAuthStore((s) => s.token);
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <StreamManager />
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<DashboardPage />} />
            <Route path="logs" element={<LogsPage />} />
            <Route path="rules" element={<RulesPage />} />
            <Route path="scenarios" element={<ScenariosPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
