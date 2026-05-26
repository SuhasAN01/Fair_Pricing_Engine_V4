"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { Header } from "@/components/layout/header";
import { Card, CardTitle } from "@/components/ui/card";
import { CardSkeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { useAuth } from "@/context/auth-context";
import { formatCurrency, formatNumber } from "@/lib/utils";

type Stats = {
  total_jobs: number;
  total_workers: number;
  total_transactions: number;
  total_negotiations: number;
  avg_fair_wage: number | null;
  avg_predicted_wage: number | null;
  underpaying_jobs_pct: number;
  skill_distribution: Record<string, number>;
  payment_unit_distribution: Record<string, number>;
};

export default function AdminPage() {
  const { user, loading: authLoading } = useAuth();
  const router = useRouter();
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (authLoading) return;
    if (!user || user.role !== "admin") {
      toast.error("Admin access required");
      router.replace("/dashboard");
      return;
    }
    api<Stats>("/analytics/admin-stats")
      .then(setStats)
      .catch(() => toast.error("Failed to load admin stats"))
      .finally(() => setLoading(false));
  }, [user, authLoading, router]);

  if (authLoading || (!user && !authLoading)) return null;
  if (user?.role !== "admin") return null;

  const metrics = [
    { label: "Total Jobs", value: stats ? formatNumber(stats.total_jobs) : null, color: "text-brand-500" },
    { label: "Total Workers", value: stats ? formatNumber(stats.total_workers) : null, color: "text-emerald-500" },
    { label: "Transactions", value: stats ? formatNumber(stats.total_transactions) : null, color: "text-amber-500" },
    { label: "Negotiations", value: stats ? formatNumber(stats.total_negotiations) : null, color: "text-purple-500" },
    { label: "Avg Fair Wage", value: stats?.avg_fair_wage ? formatCurrency(stats.avg_fair_wage) : null, color: "text-cyan-500" },
    { label: "Underpaying %", value: stats ? `${stats.underpaying_jobs_pct}%` : null, color: "text-accent" },
  ];

  return (
    <>
      <Header title="Admin Dashboard" subtitle="System-wide platform statistics" />
      <main className="p-8 space-y-6">
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          {metrics.map(({ label, value, color }) =>
            loading ? (
              <CardSkeleton key={label} />
            ) : (
              <Card key={label} className="text-center py-4">
                <p className="text-xs text-slate-500">{label}</p>
                <p className={`mt-1 text-xl font-bold ${color}`}>{value ?? "—"}</p>
              </Card>
            )
          )}
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardTitle>Skill Distribution</CardTitle>
            <div className="mt-4 space-y-2">
              {stats && Object.entries(stats.skill_distribution).map(([tier, count]) => (
                <div key={tier} className="flex items-center justify-between">
                  <span className="text-sm text-slate-600 dark:text-slate-300">{tier}</span>
                  <span className="font-semibold text-brand-500">{formatNumber(count)}</span>
                </div>
              ))}
              {!stats && loading && <div className="animate-pulse h-24 bg-slate-100 dark:bg-slate-800 rounded" />}
            </div>
          </Card>

          <Card>
            <CardTitle>Payment Units</CardTitle>
            <div className="mt-4 space-y-2">
              {stats && Object.entries(stats.payment_unit_distribution).map(([unit, count]) => (
                <div key={unit} className="flex items-center justify-between">
                  <span className="text-sm text-slate-600 dark:text-slate-300">{unit}</span>
                  <span className="font-semibold text-emerald-500">{formatNumber(count)}</span>
                </div>
              ))}
              {!stats && loading && <div className="animate-pulse h-24 bg-slate-100 dark:bg-slate-800 rounded" />}
            </div>
          </Card>
        </div>

        {/* Raw JSON for debugging */}
        <Card>
          <CardTitle>Raw System Data</CardTitle>
          <pre className="mt-4 overflow-auto rounded-xl bg-slate-100 dark:bg-slate-800 p-4 text-xs text-slate-700 dark:text-slate-300 max-h-96">
            {JSON.stringify(stats, null, 2)}
          </pre>
        </Card>
      </main>
    </>
  );
}
