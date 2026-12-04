import { useEffect, useState } from 'react';
import { API_BASE } from '../../core/lib/api';
import { useAuthStore } from '../../core/stores/auth.store';
import { useStreamStore } from '../../core/stores/stream.store';

export function useEventStream(
  endpoint: 'logs' | 'alerts',
  enabled: boolean = true
) {
  const token = useAuthStore((s) => s.token);
  const addEvent = useStreamStore((s) => s.addEvent);
  const addAlert = useStreamStore((s) => s.addAlert);
  const [retryTick, setRetryTick] = useState(0);

  useEffect(() => {
    if (!enabled || !token) return;

    const url = `${API_BASE}/${endpoint}/stream?token=${encodeURIComponent(token)}`;
    const source = new EventSource(url);
    let reconnectTimer: ReturnType<typeof setTimeout> | null = null;

    source.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (endpoint === 'logs') {
          addEvent(data);
        } else {
          addAlert(data);
        }
      } catch {
        // Ignore malformed payloads
      }
    };

    source.onerror = () => {
      source.close();
      reconnectTimer = setTimeout(() => {
        setRetryTick((n) => n + 1);
      }, 3000);
    };

    return () => {
      if (reconnectTimer) clearTimeout(reconnectTimer);
      source.close();
    };
  }, [token, endpoint, enabled, addEvent, addAlert, retryTick]);
}
