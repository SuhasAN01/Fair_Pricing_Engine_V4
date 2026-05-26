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
import { motion } from "framer-motion";

type Round = { round: number; worker_ask: number; employer_offer: number };

export default function NegotiationPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<{ final_wage: number; rounds: Round[]; status: string } | null>(null);
  const [form, setForm] = useState({
    worker_expected_wage: 1200,
    employer_offer: 1000,
    max_rounds: 5,
  });

  const simulate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api<{ final_wage: number; rounds: Round[]; status: string }>("/simulate-negotiation", {
        method: "POST",
        body: JSON.stringify(form),
      });
      setResult(res);
      toast.success(`Agreement: ${res.status}`);
    } catch (err: unknown) {
      toast.error(err instanceof Error ? err.message : "Simulation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Header title="Negotiation Simulation" />
      <main className="grid gap-8 p-8 lg:grid-cols-2">
        <Card>
          <CardTitle>Agent Negotiation</CardTitle>
          <form onSubmit={simulate} className="mt-4 space-y-4">
            <div>
              <Label>Worker Expected Wage (₹)</Label>
              <Input type="number" value={form.worker_expected_wage}
                onChange={(e) => setForm({ ...form, worker_expected_wage: +e.target.value })} />
            </div>
            <div>
              <Label>Employer Offer (₹)</Label>
              <Input type="number" value={form.employer_offer}
                onChange={(e) => setForm({ ...form, employer_offer: +e.target.value })} />
            </div>
            <Button type="submit" disabled={loading} className="w-full">
              {loading ? "Simulating..." : "Run Negotiation"}
            </Button>
          </form>
        </Card>
        {result && (
          <Card>
            <CardTitle>Negotiation Timeline</CardTitle>
            <p className="mt-2 text-3xl font-bold text-emerald-500">{formatCurrency(result.final_wage)}</p>
            <p className="text-sm text-slate-500 capitalize mb-4">Status: {result.status}</p>
            <div className="space-y-3">
              {result.rounds.map((r) => (
                <motion.div
                  key={r.round}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="rounded-lg border p-3 dark:border-slate-700"
                >
                  <p className="font-medium">Round {r.round}</p>
                  <p className="text-sm">Worker asks: {formatCurrency(r.worker_ask)}</p>
                  <p className="text-sm">Employer offers: {formatCurrency(r.employer_offer)}</p>
                </motion.div>
              ))}
            </div>
          </Card>
        )}
      </main>
    </>
  );
}
