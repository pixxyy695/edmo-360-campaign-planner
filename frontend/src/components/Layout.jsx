import { ClipboardList, LogOut, Megaphone, ScrollText } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth";

const links = [
  { to: "/", label: "Dashboard", icon: Megaphone, end: true },
  { to: "/brief", label: "New brief", icon: ClipboardList },
  { to: "/audit", label: "Audit history", icon: ScrollText },
];

export default function Layout() {
  const { user, logout } = useAuth();
  return (
    <div className="min-h-screen bg-slate-50 lg:grid lg:grid-cols-[240px_1fr]">
      <aside className="border-b border-slate-200 bg-white lg:border-b-0 lg:border-r">
        <div className="flex items-center justify-between gap-4 px-5 py-4 lg:block">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">Connected University</p>
            <p className="text-lg font-semibold text-slate-900">EDMO 360</p>
            <p className="text-xs text-slate-500">Campaign planner</p>
          </div>
          <nav className="flex gap-1 lg:mt-6 lg:flex-col">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                end={link.end}
                className={({ isActive }) =>
                  `inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium ${
                    isActive ? "bg-indigo-50 text-indigo-700" : "text-slate-600 hover:bg-slate-100"
                  }`
                }
              >
                <link.icon className="h-4 w-4" />
                <span className="hidden sm:inline">{link.label}</span>
              </NavLink>
            ))}
          </nav>
        </div>
        <div className="hidden border-t border-slate-200 px-5 py-4 lg:block">
          <p className="text-sm font-medium text-slate-900">{user?.full_name}</p>
          <p className="truncate text-xs text-slate-500">{user?.email}</p>
          <button
            onClick={logout}
            className="mt-3 inline-flex items-center gap-2 text-sm font-medium text-slate-600 hover:text-slate-900"
          >
            <LogOut className="h-4 w-4" />
            Sign out
          </button>
        </div>
      </aside>
      <div>
        <div className="flex items-center justify-end border-b border-slate-200 bg-white px-4 py-2 lg:hidden">
          <button onClick={logout} className="inline-flex items-center gap-2 text-sm text-slate-600">
            <LogOut className="h-4 w-4" />
            Sign out
          </button>
        </div>
        <main className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
