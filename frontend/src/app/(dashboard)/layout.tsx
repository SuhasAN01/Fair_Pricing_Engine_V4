"use client";

import { ProtectedRoute } from "@/components/protected-route";
import { Header } from "@/components/layout/header";
import { Sidebar } from "@/components/layout/sidebar";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-slate-50 dark:bg-slate-950">
        <Sidebar />
        <div className="pl-64">
          {children}
        </div>
      </div>
    </ProtectedRoute>
  );
}
