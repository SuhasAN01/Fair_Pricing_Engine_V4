"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  Brain,
  Briefcase,
  HandshakeIcon,
  Home,
  LogOut,
  Settings,
  Shield,
  Users,
} from "lucide-react";
import { useAuth } from "@/context/auth-context";
import { useTheme } from "@/context/theme-context";

const NAV = [
  { href: "/dashboard",       label: "Dashboard",       icon: Home },
  { href: "/analytics",      label: "Analytics",       icon: BarChart3 },
  { href: "/wage-prediction", label: "Wage Prediction",  icon: Brain },
  { href: "/job-analysis",   label: "Job Analysis",     icon: Briefcase },
  { href: "/worker-matching", label: "Worker Matching",  icon: Users },
  { href: "/negotiation",    label: "Negotiation",      icon: HandshakeIcon },
  { href: "/settings",       label: "Settings",         icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();

  return (
    <aside className="fixed inset-y-0 left-0 z-50 flex w-64 flex-col bg-slate-900 dark:bg-slate-950 border-r border-slate-800">
      {/* Logo */}
      <div className="flex h-16 items-center gap-3 px-6 border-b border-slate-800">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-accent font-bold text-white text-sm">
          S
        </div>
        <span className="text-lg font-bold text-white">Shramic</span>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {NAV.map(({ href, label, icon: Icon }) => {
          const active = pathname === href || pathname.startsWith(href + "/");
          return (
            <Link
              key={href}
              href={href}
              className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors duration-150 ${
                active
                  ? "bg-brand-500/20 text-brand-400"
                  : "text-slate-400 hover:bg-slate-800 hover:text-white"
              }`}
            >
              <Icon size={18} className={active ? "text-brand-400" : ""} />
              {label}
            </Link>
          );
        })}

        {user?.role === "admin" && (
          <Link
            href="/admin"
            className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors duration-150 ${
              pathname === "/admin"
                ? "bg-accent/20 text-accent"
                : "text-slate-400 hover:bg-slate-800 hover:text-white"
            }`}
          >
            <Shield size={18} />
            Admin
          </Link>
        )}
      </nav>

      {/* Footer */}
      <div className="border-t border-slate-800 p-4 space-y-3">
        <button
          onClick={toggleTheme}
          className="w-full flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
        >
          {theme === "dark" ? "☀️" : "🌙"}
          {theme === "dark" ? "Light Mode" : "Dark Mode"}
        </button>
        {user && (
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-brand-500/20 text-brand-400 text-xs font-bold">
              {user.full_name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-medium text-white truncate">{user.full_name}</p>
              <p className="text-xs text-slate-500 truncate">{user.role}</p>
            </div>
            <button
              onClick={logout}
              title="Logout"
              className="text-slate-500 hover:text-accent transition-colors"
            >
              <LogOut size={16} />
            </button>
          </div>
        )}
      </div>
    </aside>
  );
}
