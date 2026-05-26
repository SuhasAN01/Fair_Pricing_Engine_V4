"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Briefcase, TrendingUp, Users, Wallet } from "lucide-react";
import { Header } from "@/components/layout/header";
import { Card, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { formatCurrency as fmt } from "@/lib/utils";
import Link from "next/link";
import { Button } from "@/components/ui/button";

type Summary = {
  total_jobs: number;
  total_workers: number;
  total_transactions: number;
  avg_fair_wage: number | null;
  underpaying_jobs_pct: number;
};

export default function DashboardPage() {
  const [summary, setSummary] = useState<Summary | null>(null);

  useEffect(() => {
    api<Summary>("/analytics/summary").then(setSummary).catch(() => setSummary(null));
  }, []);

  const stats = [
    { label: "Total Jobs", value: summary?.total_jobs ?? "—", icon: Briefcase, color: "text-brand-500" },
    { label: "Workers", value: summary?.total_workers ?? "—", icon: Users, color: "text-emerald-500" },
    { label: "Avg Fair Wage", value: summary?.avg_fair_wage ? fmt(summary.avg_fair_wage) : "—", icon: Wallet, color: "text-amber-500" },
    { label: "Underpaying", value: summary ? `${summary.underpaying_jobs_pct}%` : "—", icon: TrendingUp, color: "text-accent" },
  ];

  return (
    <>
      <Header title="Dashboard" />
      <main className="p-8">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {stats.map((s) => (
            <Card key={s.label} className="animate-slide-up">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-500">{s.label}</p>
                  <p className="mt-1 text-2xl font-bold">{s.value}</p>
                </div>
                <s.icon className={s.color} size={32} />
              </div>
            </Card>
          ))}
        </motion.div>

        <div className="mt-8 grid gap-6 lg:grid-cols-2">
          <Card>
            <CardTitle>Quick Actions</CardTitle>
            <div className="mt-4 flex flex-wrap gap-3">
              <Link href="/wage-prediction"><Button>Predict Wage</Button></Link>
              <Link href="/job-analysis"><Button variant="outline">Analyze Job</Button></Link>
              <Link href="/worker-matching"><Button variant="outline">Match Workers</Button></Link>
              <Link href="/negotiation"><Button variant="accent">Simulate Negotiation</Button></Link>
            </div>
          </Card>
          <Card>
            <CardTitle>Platform Overview</CardTitle>
            <p className="mt-3 text-sm text-slate-500 leading-relaxed">
              Shramic Fair Labour Pricing Engine combines ML wage models, rule-based NLP for urban jobs,
              federated learning, and multi-agent negotiation to ensure transparent, legally compliant wages.
            </p>
          </Card>
        </div>
      </main>
    </>
  );
}
