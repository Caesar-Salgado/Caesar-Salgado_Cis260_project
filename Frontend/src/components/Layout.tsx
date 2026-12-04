import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../core/stores/auth.store';
import { useStreamStore } from '../core/stores/stream.store';

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard' },
  { to: '/logs', label: 'Log Explorer' },
  { to: '/rules', label: 'Detection Rules' },
  { to: '/scenarios', label: 'Attack Scenarios' },
];

export function Layout() {
  const { user, logout } = useAuthStore();
  const liveEventCount = useStreamStore((s) => s.events.length);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex">
      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 border-r border-slate-800 flex flex-col">
        <div className="p-5 border-b border-slate-800">
          <div className="flex items-center gap-2">
            <span className="h-2.5 w-2.5 rounded-full bg-emerald-400 animate-pulse" />
            <h1 className="text-lg font-bold tracking-tight text-white">
              SENTINEL SIEM
            </h1>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Stream Buffer: {liveEventCount} events
          </p>
        </div>

        <nav className="flex-1 p-3 space-y-1">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === '/'}
              className={({ isActive }) =>
                `block px-3 py-2.5 rounded-lg text-sm font-medium transition ${
                  isActive
                    ? 'bg-indigo-600 text-white'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="p-4 border-t border-slate-800 text-xs">
          <div className="text-slate-300 font-medium">{user?.username}</div>
          <div className="text-slate-500 uppercase mb-3">{user?.role}</div>
          <button
            onClick={handleLogout}
            className="w-full py-1.5 px-3 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 transition"
          >
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-6">
        <Outlet />
      </main>
    </div>
  );
}
