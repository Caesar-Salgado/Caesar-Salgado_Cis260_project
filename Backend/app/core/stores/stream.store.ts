// src/core/stores/stream.store.ts
import { create } from 'zustand';
import type { Alert, LogEvent } from '../../types/siem';

interface StreamState {
  events: LogEvent[];
  alerts: Alert[];
  addEvent: (event: LogEvent) => void;
  addAlert: (alert: Alert) => void;
  clearEvents: () => void;
}

export const useStreamStore = create<StreamState>((set) => ({
  events: [],
  alerts: [],
  addEvent: (event) =>
    set((state) => ({
      events: [...state.events, event].slice(-100),
    })),
  addAlert: (alert) =>
    set((state) => ({
      alerts: [...state.alerts, alert].slice(-50),
    })),
  clearEvents: () => set({ events: [], alerts: [] }),
}));
