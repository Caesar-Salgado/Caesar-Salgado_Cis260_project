import { useState } from 'react';
import { usePivot } from '../api/hooks/useDashboard';
import { useLogs } from '../api/hooks/useLogs';
import { SeverityBadge } from '../components/SeverityBadge';
import { useStreamStore } from '../core/stores/stream.store';

export function LogsPage() {
  const [sourceFilter, setSourceFilter] = useState('');
  const [pivotTarget, setPivotTarget] = useState<{ field: string; value: string } | null>(null);

  const liveEvents = useStreamStore((s) => s.events);
  const { data: historicalLogs = [] } = useLogs({
    source_type: sourceFilter || undefined,
    limit: 100,
  });

  const { data: pivotResults = [], isFetching: isPivoting } = usePivot(
    pivotTarget?.field || '',
    pivotTarget?.value || '',
    Boolean(pivotTarget)
  );

  // Combine latest SSE events with historical logs
  const displayedLogs = Array.from(
    new Map([...[...liveEvents].reverse(), ...historicalLogs].map((e) => [e.id, e])).values()
  ).filter((e) => !sourceFilter || e.source_type === sourceFilter);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white">Log Explorer</h2>
          <p className="text-sm text-slate-400">
            Click any Source IP or Username to pivot across all matching telemetry.
          </p>
        </div>

        <select
          value={sourceFilter}
          onChange={(e) => setSourceFilter(e.target.value)}
          className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-sm text-white"
        >
          <option value="">All Source Types</option>
          <option value="auth">Auth</option>
          <option value="firewall">Firewall</option>
          <option value="ids">IDS</option>
          <option value="endpoint">Endpoint</option>
          <option value="dns">DNS</option>
          <option value="proxy">Proxy</option>
        </select>
      </div>

      {/* Indicator Pivot Panel */}
      {pivotTarget && (
        <div className="bg-indigo-950/40 border border-indigo-500/40 rounded-xl p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-indigo-300">
              Pivot Investigation: <span className="font-mono">{pivotTarget.field} = "{pivotTarget.value}"</span>{' '}
              ({isPivoting ? 'loading...' : `${pivotResults.length} events`})
            </h3>
            <button
              onClick={() => setPivotTarget(null)}
              className="text-xs text-slate-400 hover:text-white"
            >
              Close Pivot
            </button>
          </div>
          <div className="max-h-48 overflow-y-auto space-y-1 text-xs font-mono">
            {pivotResults.map((ev) => (
              <div key={ev.id} className="p-2 rounded bg-slate-900/80 flex justify-between gap-4">
                <span className="text-slate-400">{new Date(ev.timestamp).toLocaleTimeString()}</span>
                <span className="text-indigo-300">[{ev.source_type}] {ev.event_type}</span>
                <span className="text-slate-300 truncate flex-1">{ev.message || '-'}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Main Log Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-xs uppercase text-slate-400 bg-slate-950/60 border-b border-slate-800">
              <tr>
                <th className="py-3 px-4">Time</th>
                <th className="py-3 px-4">Severity</th>
                <th className="py-3 px-4">Source</th>
                <th className="py-3 px-4">Event Type</th>
                <th className="py-3 px-4">Source IP</th>
                <th className="py-3 px-4">Username</th>
                <th className="py-3 px-4">Message</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {displayedLogs.map((log) => (
                <tr key={log.id} className="hover:bg-slate-800/40">
                  <td className="py-2.5 px-4 text-xs font-mono text-slate-400 whitespace-nowrap">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </td>
                  <td className="py-2.5 px-4">
                    <SeverityBadge severity={log.severity} />
                  </td>
                  <td className="py-2.5 px-4 uppercase text-xs text-slate-300">{log.source_type}</td>
                  <td className="py-2.5 px-4 font-mono text-xs text-indigo-300">{log.event_type}</td>
                  <td className="py-2.5 px-4 font-mono text-xs">
                    {log.source_ip ? (
                      <button
                        onClick={() => setPivotTarget({ field: 'source_ip', value: log.source_ip! })}
                        className="text-sky-400 hover:underline"
                      >
                        {log.source_ip}
                      </button>
                    ) : (
                      '-'
                    )}
                  </td>
                  <td className="py-2.5 px-4 font-mono text-xs">
                    {log.username ? (
                      <button
                        onClick={() => setPivotTarget({ field: 'username', value: log.username! })}
                        className="text-sky-400 hover:underline"
                      >
                        {log.username}
                      </button>
                    ) : (
                      '-'
                    )}
                  </td>
                  <td className="py-2.5 px-4 text-xs text-slate-300 max-w-md truncate">
                    {log.message || '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
