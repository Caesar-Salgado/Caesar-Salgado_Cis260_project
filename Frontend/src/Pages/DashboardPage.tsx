import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useAlerts, useUpdateAlertStatus } from '../api/hooks/useAlerts';
import { useDashboardSummary, useTimeline } from '../api/hooks/useDashboard';
import { SeverityBadge } from '../components/SeverityBadge';
import { useStreamStore } from '../core/stores/stream.store';

export function DashboardPage() {
  const { data: timeline = [] } = useTimeline(24, 15);
  const { data: summary } = useDashboardSummary();
  const { data: storedAlerts = [] } = useAlerts({ limit: 20 });
  const liveAlerts = useStreamStore((s) => s.alerts);
  const updateStatus = useUpdateAlertStatus();

  // Merge live SSE alerts with persisted alerts, deduplicating by ID
  const mergedAlerts = Array.from(
    new Map([...liveAlerts, ...storedAlerts].map((a) => [a.id, a])).values()
  ).slice(0, 20);

  return (
    <div className="space-y-6">
      <header>
        <h2 className="text-2xl font-bold text-white">Security Operations Overview</h2>
        <p className="text-sm text-slate-400">
          Real-time log ingestion timeline, top attacking IPs, and active detections
        </p>
      </header>

      {/* KPI Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
          <div className="text-xs uppercase text-slate-400">Events (24h)</div>
          <div className="text-3xl font-bold text-white mt-1">
            {summary?.total_events ?? 0}
          </div>
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
          <div className="text-xs uppercase text-slate-400">Open Alerts</div>
          <div className="text-3xl font-bold text-red-400 mt-1">
            {summary?.open_alerts ?? 0}
          </div>
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
          <div className="text-xs uppercase text-slate-400">Live SSE Alerts</div>
          <div className="text-3xl font-bold text-indigo-400 mt-1">
            {liveAlerts.length}
          </div>
        </div>
      </div>

      {/* Stacked Area Timeline + Top Source IPs */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-semibold text-slate-200 mb-4">
            Event Volume & Severity Timeline (15m buckets)
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={timeline}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis
                  dataKey="timestamp"
                  tickFormatter={(v) => new Date(v).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  stroke="#64748b"
                  fontSize={12}
                />
                <YAxis stroke="#64748b" fontSize={12} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155' }}
                />
                <Area type="monotone" dataKey="critical" stackId="1" stroke="#ef4444" fill="#ef4444" fillOpacity={0.6} />
                <Area type="monotone" dataKey="high" stackId="1" stroke="#f97316" fill="#f97316" fillOpacity={0.5} />
                <Area type="monotone" dataKey="medium" stackId="1" stroke="#eab308" fill="#eab308" fillOpacity={0.4} />
                <Area type="monotone" dataKey="count" stackId="2" stroke="#6366f1" fill="#6366f1" fillOpacity={0.2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-semibold text-slate-200 mb-4">Top Source IPs</h3>
          <div className="space-y-3">
            {(summary?.top_sources ?? []).map((src: { source_ip: string; count: number }) => (
              <div key={src.source_ip} className="flex items-center justify-between text-sm">
                <span className="font-mono text-slate-300">{src.source_ip}</span>
                <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-200 font-semibold">
                  {src.count}
                </span>
              </div>
            ))}
            {(!summary?.top_sources || summary.top_sources.length === 0) && (
              <p className="text-xs text-slate-500">No source IP telemetry recorded yet.</p>
            )}
          </div>
        </div>
      </div>

      {/* Live & Recent Alerts Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <h3 className="text-sm font-semibold text-slate-200 mb-4">Recent Correlation Alerts</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-xs uppercase text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-2 pr-4">Severity</th>
                <th className="py-2 pr-4">Rule</th>
                <th className="py-2 pr-4">Source IP</th>
                <th className="py-2 pr-4">User / Host</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {mergedAlerts.map((alert) => (
                <tr key={alert.id} className="hover:bg-slate-800/40">
                  <td className="py-3 pr-4">
                    <SeverityBadge severity={alert.severity} />
                  </td>
                  <td className="py-3 pr-4 font-medium text-white">{alert.rule_name}</td>
                  <td className="py-3 pr-4 font-mono text-slate-300">{alert.source_ip || '-'}</td>
                  <td className="py-3 pr-4 text-slate-300">
                    {alert.username || '-'} @ {alert.hostname || '-'}
                  </td>
                  <td className="py-3 pr-4 uppercase text-xs text-slate-400">{alert.status}</td>
                  <td className="py-3 text-right space-x-2">
                    {alert.status === 'open' && (
                      <button
                        onClick={() => updateStatus.mutate({ id: alert.id, status: 'acknowledged' })}
                        className="px-2.5 py-1 rounded bg-amber-600/20 text-amber-300 hover:bg-amber-600/30 text-xs"
                      >
                        Acknowledge
                      </button>
                    )}
                    {alert.status !== 'resolved' && (
                      <button
                        onClick={() => updateStatus.mutate({ id: alert.id, status: 'resolved' })}
                        className="px-2.5 py-1 rounded bg-emerald-600/20 text-emerald-300 hover:bg-emerald-600/30 text-xs"
                      >
                        Resolve
                      </button>
                    )}
                  </td>
                </tr>
              ))}
              {mergedAlerts.length === 0 && (
                <tr>
                  <td colSpan={6} className="py-6 text-center text-slate-500 text-xs">
                    No alerts triggered yet. Run an attack scenario to test detection rules.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
