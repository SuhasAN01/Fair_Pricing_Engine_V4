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

type Match = {
  worker_id: string;
  skill_tier: number;
  experience_years: number;
  rating: number;
  distance_km: number;
  expected_wage: number;
  score: number;
};

export default function WorkerMatchingPage() {
  const [loading, setLoading] = useState(false);
  const [matches, setMatches] = useState<Match[]>([]);
  const [form, setForm] = useState({
    title: "Electrician Repair",
    fair_wage: 1000,
    skill_required: 3,
    num_workers: 20,
  });

  const match = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api<{ matches: Match[] }>("/match-workers", {
        method: "POST",
        body: JSON.stringify(form),
      });
      setMatches(res.matches);
      toast.success(`Found ${res.matches.length} top matches`);
    } catch (err: unknown) {
      toast.error(err instanceof Error ? err.message : "Matching failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Header title="Worker Matching" />
      <main className="p-8">
        <div className="grid gap-8 lg:grid-cols-3">
          <Card className="lg:col-span-1">
            <CardTitle>Match Configuration</CardTitle>
            <form onSubmit={match} className="mt-4 space-y-4">
              <div>
                <Label>Job Title</Label>
                <Input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
              </div>
              <div>
                <Label>Fair Wage (₹)</Label>
                <Input type="number" value={form.fair_wage}
                  onChange={(e) => setForm({ ...form, fair_wage: +e.target.value })} />
              </div>
              <div>
                <Label>Skill Required (1-4)</Label>
                <Input type="number" min={1} max={4} value={form.skill_required}
                  onChange={(e) => setForm({ ...form, skill_required: +e.target.value })} />
              </div>
              <Button type="submit" disabled={loading} className="w-full">
                {loading ? "Matching..." : "Find Top Workers"}
              </Button>
            </form>
          </Card>
          <Card className="lg:col-span-2">
            <CardTitle>Top Matches</CardTitle>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-slate-500">
                    <th className="pb-2">Worker</th>
                    <th>Skill</th>
                    <th>Exp</th>
                    <th>Rating</th>
                    <th>Dist</th>
                    <th>Expected</th>
                    <th>Score</th>
                  </tr>
                </thead>
                <tbody>
                  {matches.map((m) => (
                    <tr key={m.worker_id} className="border-b border-slate-100 dark:border-slate-800">
                      <td className="py-3 font-mono text-xs">{m.worker_id}</td>
                      <td>{m.skill_tier}</td>
                      <td>{m.experience_years}y</td>
                      <td>{m.rating}</td>
                      <td>{m.distance_km}km</td>
                      <td>{formatCurrency(m.expected_wage)}</td>
                      <td className="font-bold text-brand-500">{m.score}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {matches.length === 0 && <p className="py-8 text-center text-slate-500">No matches yet</p>}
            </div>
          </Card>
        </div>
      </main>
    </>
  );
}
