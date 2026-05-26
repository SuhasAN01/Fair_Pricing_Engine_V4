"use client";

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";

const COLORS = ["#4361ee", "#f72585", "#4cc9f0", "#7209b7", "#06d6a0", "#ffd60a"];

export default function PaymentChart({ data }: { data: Record<string, number> }) {
  const chartData = Object.entries(data)
    .slice(0, 6)
    .map(([name, value]) => ({ name, value }));

  if (!chartData.length) {
    return (
      <div className="flex h-full items-center justify-center text-sm text-slate-400">
        No data available
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height="100%">
      <PieChart>
        <Pie
          data={chartData}
          dataKey="value"
          nameKey="name"
          cx="50%"
          cy="45%"
          outerRadius={80}
          label={({ name, percent }) =>
            percent > 0.05 ? `${name} (${(percent * 100).toFixed(0)}%)` : ""
          }
          labelLine={false}
        >
          {chartData.map((_, i) => (
            <Cell key={i} fill={COLORS[i % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{
            backgroundColor: "#1e293b",
            border: "1px solid #334155",
            borderRadius: "8px",
            color: "#f8fafc",
          }}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}
