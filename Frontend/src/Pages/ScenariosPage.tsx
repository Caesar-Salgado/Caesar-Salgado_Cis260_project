import {
  useCancelScenario,
  usePlaybooks,
  useScenarioRuns,
  useStartScenario,
} from '../api/hooks/useScenarios';

export function ScenariosPage() {
  const { data: playbookData } = usePlaybooks();
  const { data: runData } = useScenarioRuns();
  const startScenario = useStartScenario();
  const cancelScenario = useCancelScenario();

  const playbooks = playbookData?.playbooks ?? [];
  const runs = runData?.runs ?? [];

  return (
    <div className="space-y-6">
      <header>
        <h2 className="text-2xl font-bold text-white">Attack Scenario Playback</h2>
        <p className="text-sm text-slate-400">
          Replay realistic multi-step YAML attack playbooks through the live ingestion and correlation pipeline.
        </p>
      </header>

      {/* Available YAML Playbooks */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {playbooks.map((pb) => (
          <div
            key={pb.name}
            className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between"
          >
            <div>
              <div className="flex flex-wrap gap-1.5 mb-2">
                {pb.mitre_techniques.map((tid) => (
                  <span
                    key={tid}
                    className="text-xs font-mono px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30"
                  >
                    {tid}
                  </span>
                ))}
              </div>
              <h3 className="text-lg font-semibold text-white">{pb.title}</h3>
              <p className="text-sm text-slate-400 mt-1">{pb.description}</p>
            </div>

            <div className="mt-4 pt-4 border-t border-slate-800 flex items-center justify-between">
              <span className="text-xs text-slate-400">{pb.step_count} simulated events</span>
              <button
                onClick={() => startScenario.mutate(pb.name)}
                disabled={startScenario.isPending}
                className="px-4 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-xs font-semibold text-white transition"
              >
                Run Scenario
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Execution History & Progress */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <h3 className="text-sm font-semibold text-slate-200 mb-4">Scenario Runs</h3>
        <div className="space-y-3">
          {runs.map((run) => {
            const pct =
              run.total_steps > 0
                ? Math.round((run.completed_steps / run.total_steps) * 100)
                : 0;
            const isActive = run.status === 'running' || run.status === 'pending';

            return (
              <div
                key={run.id}
                className="p-4 rounded-lg bg-slate-950 border border-slate-800 flex flex-wrap items-center justify-between gap-4"
              >
                <div className="flex-1 min-w-[200px]">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-white text-sm">{run.title}</span>
                    <span className="text-xs uppercase px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                      {run.status}
                    </span>
                  </div>
                  <div className="w-full bg-slate-800 h-2 rounded-full mt-2 overflow-hidden">
                    <div
                      className="bg-indigo-500 h-full transition-all duration-300"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <div className="text-xs text-slate-400 mt-1">
                    Step {run.completed_steps} of {run.total_steps} ({pct}%)
                  </div>
                </div>

                {isActive && (
                  <button
                    onClick={() => cancelScenario.mutate(run.id)}
                    className="px-3 py-1.5 rounded bg-red-600/20 text-red-300 hover:bg-red-600/30 text-xs font-medium"
                  >
                    Cancel Run
                  </button>
                )}
              </div>
            );
          })}
          {runs.length === 0 && (
            <p className="text-xs text-slate-500">No scenario runs executed yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}
