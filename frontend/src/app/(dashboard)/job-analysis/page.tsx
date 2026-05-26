"use client";

import { useState } from "react";
import { toast } from "sonner";
import { Header } from "@/components/layout/header";
import { Button } from "@/components/ui/button";
import { Card, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { api } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

type Analysis = {
  computed_fair_wage: number;
  total_multiplier: number;
  inferred_skill_tier: string;
  wage_explanation: string;
  offered_vs_fair: string;
  was_clamped: boolean;
  market_signal_detected: boolean;
};

export default function JobAnalysisPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Analysis | null>(null);
  const [form, setForm] = useState({
    title: "Electrician",
    description: "Complex wiring fault in commercial premises. Govt licensed technician required. Same-day urgent service.",
    payment_unit: "per hour",
    offered_wage_min: 200,
    offered_wage_max: 400,
    urgency: "Today",
  });

  const analyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api<Analysis>("/analyze-job", { method: "POST", body: JSON.stringify(form) });
      setResult(res);
      toast.success("Job analyzed");
    } catch (err: unknown) {
      toast.error(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Header title="Job Analysis" />
      <main className="grid gap-8 p-8 lg:grid-cols-2">
        <Card>
          <CardTitle>NLP Job Description Analyzer</CardTitle>
          <form onSubmit={analyze} className="mt-4 space-y-4">
            <div>
              <Label>Job Title</Label>
              <Input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
            </div>
            <div>
              <Label>Description</Label>
              <textarea
                className="w-full rounded-lg border px-4 py-2 dark:bg-slate-800 min-h-[120px]"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Min Offer (₹)</Label>
                <Input type="number" value={form.offered_wage_min}
                  onChange={(e) => setForm({ ...form, offered_wage_min: +e.target.value })} />
              </div>
              <div>
                <Label>Max Offer (₹)</Label>
                <Input type="number" value={form.offered_wage_max}
                  onChange={(e) => setForm({ ...form, offered_wage_max: +e.target.value })} />
              </div>
            </div>
            <Button type="submit" disabled={loading} className="w-full">
              {loading ? "Analyzing..." : "Analyze Fair Wage"}
            </Button>
          </form>
        </Card>
        {result && (
          <Card>
            <CardTitle>Results</CardTitle>
            <div className="mt-4 space-y-3">
              <p className="text-3xl font-bold text-brand-500">{formatCurrency(result.computed_fair_wage)}</p>
              <p><span className="text-slate-500">Multiplier:</span> {result.total_multiplier}×</p>
              <p><span className="text-slate-500">Skill:</span> {result.inferred_skill_tier}</p>
              <p><span className="text-slate-500">Verdict:</span> <span className="capitalize font-medium">{result.offered_vs_fair}</span></p>
              {result.market_signal_detected && <p className="text-amber-500 text-sm">Market demand spike detected</p>}
              <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300 border-t pt-4">{result.wage_explanation}</p>
            </div>
          </Card>
        )}
      </main>
    </>
  );
}
