"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Brain, Handshake, Shield, TrendingUp, Users } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-white gradient-mesh">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <div className="flex items-center gap-2">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-accent font-bold">S</div>
          <span className="text-xl font-bold">Shramic</span>
        </div>
        <div className="flex gap-3">
          <Link href="/login"><Button variant="ghost">Login</Button></Link>
          <Link href="/register"><Button>Get Started</Button></Link>
        </div>
      </nav>

      <section className="mx-auto max-w-6xl px-6 py-24 text-center">
        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-5xl font-extrabold tracking-tight md:text-7xl"
        >
          Fair wages.{" "}
          <span className="bg-gradient-to-r from-brand-500 to-accent bg-clip-text text-transparent">
            Powered by AI.
          </span>
        </motion.h1>
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="mx-auto mt-6 max-w-2xl text-lg text-slate-400"
        >
          Enterprise-grade labour pricing engine with ML wage prediction, NLP job analysis,
          intelligent worker matching, and agent-based negotiation simulation.
        </motion.p>
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mt-10 flex justify-center gap-4"
        >
          <Link href="/register">
            <Button size="lg" className="gap-2">
              Start Free <ArrowRight size={18} />
            </Button>
          </Link>
          <Link href="/login">
            <Button size="lg" variant="outline">View Demo</Button>
          </Link>
        </motion.div>
      </section>

      <section className="mx-auto grid max-w-6xl gap-6 px-6 pb-24 md:grid-cols-2 lg:grid-cols-4">
        {[
          { icon: Brain, title: "ML Wage Prediction", desc: "Random Forest model trained on 10K+ transactions" },
          { icon: TrendingUp, title: "NLP Job Analysis", desc: "U1-U6 parameter extraction with transparent explanations" },
          { icon: Users, title: "Smart Matching", desc: "Score workers by skill, distance, and wage alignment" },
          { icon: Handshake, title: "Negotiation AI", desc: "Multi-round agent simulation for fair agreements" },
        ].map((f, i) => (
          <motion.div
            key={f.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 * i }}
            className="glass rounded-2xl p-6"
          >
            <f.icon className="mb-4 text-brand-500" size={32} />
            <h3 className="font-semibold">{f.title}</h3>
            <p className="mt-2 text-sm text-slate-400">{f.desc}</p>
          </motion.div>
        ))}
      </section>

      <footer className="border-t border-slate-800 py-8 text-center text-sm text-slate-500">
        <Shield className="mx-auto mb-2" size={20} />
        Karnataka Gig Workers Act compliant · Federated learning ready
      </footer>
    </div>
  );
}
