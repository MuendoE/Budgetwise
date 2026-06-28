import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { DashboardSummary } from "../types";
import { colorFor, formatMoney } from "../util";

export function Dashboard() {
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.summary().then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <div className="alert error">{error}</div>;
  if (!data) return <div className="muted">Loading…</div>;

  const cur = data.currency;
  const maxSpend = Math.max(1, ...data.spend_by_category.map((c) => c.total));

  return (
    <div>
      <header className="page-head">
        <h1>Dashboard</h1>
        <span className="muted small">This month</span>
      </header>

      <div className="stat-grid">
        <Stat label="Net worth" value={formatMoney(data.net_worth, cur)} accent="blue" />
        <Stat label="Income" value={formatMoney(data.income_this_month, cur)} accent="green" />
        <Stat label="Expenses" value={formatMoney(data.expenses_this_month, cur)} accent="red" />
        <Stat
          label="Net this month"
          value={formatMoney(data.net_this_month, cur)}
          accent={data.net_this_month >= 0 ? "green" : "red"}
        />
      </div>

      <section className="card">
        <h2>Spending by category</h2>
        {data.spend_by_category.length === 0 ? (
          <p className="muted">No expenses yet this month. Import a statement or add a transaction.</p>
        ) : (
          <div className="bars">
            {data.spend_by_category.map((c) => (
              <div className="bar-row" key={c.category_id ?? "uncat"}>
                <span className="bar-label">{c.category_name}</span>
                <div className="bar-track">
                  <div className="bar-fill" style={{
                    width: `${(c.total / maxSpend) * 100}%`,
                    background: colorFor(c.category_name),
                  }} />
                </div>
                <span className="bar-value">{formatMoney(c.total, cur)}</span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

function Stat({ label, value, accent }: { label: string; value: string; accent: string }) {
  return (
    <div className={`stat ${accent}`}>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
    </div>
  );
}
