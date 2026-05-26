"use client";

import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { Header } from "@/components/layout/header";
import { Card, CardTitle } from "@/components/ui/card";
import { CardSkeleton } from "@/components/ui/skeleton";
import { api } from "@/lib/api";
import { formatCurrency, formatNumber } from "@/lib/utils";

// Dynamic import to avoid SSR hydration issues with recharts
const SkillChart = dynamic(() => import("@/components/charts/skill-chart"), { ssr: false });
const PaymentChart = dynamic(() => import("@/components/charts/payment-chart"), { ssr: false });

type Summary = {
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

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api<Summary>("/analytics/summary")
      .then(setSummary)
      .catch(() => setSummary(null))
      .finally(() => setLoading(false));
  }, []);

  const metrics = [
    { label: "Total Jobs", value: summary ? formatNumber(summary.total_jobs) : null },
    { label: "Total Workers", value: summary ? formatNumber(summary.total_workers) : null },
    { label: "Transactions", value: summary ? formatNumber(summary.total_transactions) : null },
    { label: "Avg Fair Wage", value: summary?.avg_fair_wage ? formatCurrency(summary.avg_fair_wage) : null },
    { label: "Underpaying Jobs", value: summary ? `${summary.underpaying_jobs_pct}%` : null },
    { label: "Negotiations", value: summary ? formatNumber(summary.total_negotiations) : null },
  ];

  return (
    <>
      <Header title="Analytics Dashboard" subtitle="Platform-wide metrics and distributions" />
      <main className="p-8 space-y-6">
        {/* Metric Cards */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          {metrics.map(({ label, value }) =>
            loading ? (
              <CardSkeleton key={label} />
            ) : (
              <Card key={label} className="text-center py-4">
                <p className="text-xs text-slate-500 dark:text-slate-400">{label}</p>
                <p className="mt-1 text-xl font-bold text-slate-900 dark:text-white">
                  {value ?? "—"}
                </p>
              </Card>
            )
          )}
        </div>

        {/* Charts */}
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardTitle>Skill Distribution</CardTitle>
            <div className="h-64 mt-4">
              {loading ? (
                <div className="h-full animate-pulse bg-slate-100 dark:bg-slate-800 rounded-lg" />
              ) : (
                <SkillChart data={summary?.skill_distribution ?? {}} />
              )}
            </div>
          </Card>
          <Card>
            <CardTitle>Payment Unit Breakdown</CardTitle>
            <div className="h-64 mt-4">
              {loading ? (
                <div className="h-full animate-pulse bg-slate-100 dark:bg-slate-800 rounded-lg" />
              ) : (
                <PaymentChart data={summary?.payment_unit_distribution ?? {}} />
              )}
            </div>
          </Card>
        </div>

        {/* Underpaying Alert */}
        {summary && summary.underpaying_jobs_pct > 20 && (
          <Card className="border-l-4 border-l-accent bg-accent/5">
            <p className="text-sm font-medium text-accent">
              ⚠️ {summary.underpaying_jobs_pct}% of jobs are underpaying workers based on ML fair wage analysis.
            </p>
          </Card>
        )}
      </main>
    </>
  );
}
