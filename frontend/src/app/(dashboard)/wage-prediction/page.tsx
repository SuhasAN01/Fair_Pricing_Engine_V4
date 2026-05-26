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

export default function WagePredictionPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<{ predicted_wage: number; model: string } | null>(null);
  const [form, setForm] = useState({
    experience_years: 5,
    skill_tier: "Skilled",
    reputation_score: 4.2,
    complexity: "medium",
    urgency_level: "medium",
    distance_km: 10,
    payment_unit: "per hour",
  });

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api<{ predicted_wage: number; model: string }>("/predict-wage", {
        method: "POST",
        body: JSON.stringify(form),
      });
      setResult(res);
      toast.success("Prediction complete");
    } catch (err: unknown) {
      toast.error(err instanceof Error ? err.message : "Prediction failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Header title="Wage Prediction" />
      <main className="grid gap-8 p-8 lg:grid-cols-2">
        <Card>
          <CardTitle>ML Wage Predictor</CardTitle>
          <form onSubmit={handlePredict} className="mt-4 space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Experience (years)</Label>
                <Input type="number" step="0.1" value={form.experience_years}
                  onChange={(e) => setForm({ ...form, experience_years: +e.target.value })} />
              </div>
              <div>
                <Label>Distance (km)</Label>
                <Input type="number" value={form.distance_km}
                  onChange={(e) => setForm({ ...form, distance_km: +e.target.value })} />
              </div>
            </div>
            <div>
              <Label>Skill Tier</Label>
              <select className="w-full rounded-lg border px-4 py-2 dark:bg-slate-800"
                value={form.skill_tier} onChange={(e) => setForm({ ...form, skill_tier: e.target.value })}>
                {["Entry", "Semi-Skilled", "Skilled", "Highly Skilled"].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </div>
            <div>
              <Label>Payment Unit</Label>
              <select className="w-full rounded-lg border px-4 py-2 dark:bg-slate-800"
                value={form.payment_unit} onChange={(e) => setForm({ ...form, payment_unit: e.target.value })}>
                {["per hour", "per km", "per repair", "per project", "per item"].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label>Complexity</Label>
                <select className="w-full rounded-lg border px-4 py-2 dark:bg-slate-800"
                  value={form.complexity} onChange={(e) => setForm({ ...form, complexity: e.target.value })}>
                  <option>simple</option><option>medium</option><option>complex</option>
                </select>
              </div>
              <div>
                <Label>Urgency</Label>
                <select className="w-full rounded-lg border px-4 py-2 dark:bg-slate-800"
                  value={form.urgency_level} onChange={(e) => setForm({ ...form, urgency_level: e.target.value })}>
                  <option>low</option><option>medium</option><option>high</option>
                </select>
              </div>
            </div>
            <div>
              <Label>Reputation (0-5)</Label>
              <Input type="number" step="0.1" min="0" max="5" value={form.reputation_score}
                onChange={(e) => setForm({ ...form, reputation_score: +e.target.value })} />
            </div>
            <Button type="submit" disabled={loading} className="w-full">
              {loading ? "Predicting..." : "Predict Fair Wage"}
            </Button>
          </form>
        </Card>
        <Card className="flex flex-col items-center justify-center text-center">
          {result ? (
            <>
              <p className="text-sm text-slate-500">Predicted wage</p>
              <p className="mt-2 text-5xl font-bold text-brand-500">{formatCurrency(result.predicted_wage)}</p>
              <p className="mt-4 text-sm text-slate-500">Model: {result.model}</p>
            </>
          ) : (
            <p className="text-slate-500">Submit worker details to get ML prediction</p>
          )}
        </Card>
      </main>
    </>
  );
}
