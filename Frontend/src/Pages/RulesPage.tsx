import { useRules, useToggleRule } from '../api/hooks/useRules';
import { SeverityBadge } from '../components/SeverityBadge';

export function RulesPage() {
  const { data: rules = [], isLoading } = useRules();
  const toggleRule = useToggleRule();

  return (
    <div className="space-y-6">
      <header>
        <h2 className="text-2xl font-bold text-white">Correlation Rules</h2>
        <p className="text-sm text-slate-400">
          Active threshold, sequence, and aggregation detection rules evaluated on the Redis stream.
        </p>
      </header>

      {isLoading ? (
        <p className="text-sm text-slate-400">Loading detection rules...</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {rules.map((rule) => (
            <div
              key={rule.id}
              className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-2">
                  <SeverityBadge severity={rule.severity} />
                  <span className="text-xs uppercase font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                    {rule.rule_type}
                  </span>
                </div>
                <h3 className="text-lg font-semibold text-white">{rule.name}</h3>
                <p className="text-sm text-slate-400 mt-1">{rule.description}</p>
              </div>

              <div className="mt-4 pt-4 border-t border-slate-800 flex items-center justify-between">
                <span className="text-xs text-slate-400">
                  Status: <strong className={rule.enabled ? 'text-emerald-400' : 'text-slate-500'}>
                    {rule.enabled ? 'Enabled' : 'Disabled'}
                  </strong>
                </span>
                <button
                  onClick={() => toggleRule.mutate({ id: rule.id, enabled: !rule.enabled })}
                  className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-white transition"
                >
                  {rule.enabled ? 'Disable' : 'Enable'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
