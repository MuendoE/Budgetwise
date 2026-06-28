import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { BudgetProgress, Category } from "../types";
import { formatMoney } from "../util";

export function Budgets() {
  const [budgets, setBudgets] = useState<BudgetProgress[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [categoryId, setCategoryId] = useState("");
  const [amount, setAmount] = useState("");
  const [period, setPeriod] = useState("monthly");
  const [error, setError] = useState("");

  const load = () => api.listBudgets().then(setBudgets);

  useEffect(() => {
    api.listCategories().then((c) => {
      const expense = c.filter((x) => !x.is_income);
      setCategories(expense);
      if (expense[0]) setCategoryId(expense[0].id);
    });
    load();
  }, []);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await api.createBudget({
        category_id: categoryId,
        amount: parseFloat(amount),
        period,
      });
      setAmount("");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create budget");
    }
  };

  const remove = async (id: string) => {
    if (!confirm("Delete this budget?")) return;
    await api.deleteBudget(id);
    load();
  };

  return (
    <div>
      <header className="page-head"><h1>Budgets</h1></header>
      {error && <div className="alert error">{error}</div>}

      <form className="card inline-form" onSubmit={submit}>
        <select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} required>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <input type="number" step="0.01" min="0" placeholder="Limit" value={amount}
          onChange={(e) => setAmount(e.target.value)} required />
        <select value={period} onChange={(e) => setPeriod(e.target.value)}>
          <option value="weekly">Weekly</option>
          <option value="monthly">Monthly</option>
          <option value="yearly">Yearly</option>
        </select>
        <button className="btn primary">Add budget</button>
      </form>

      <div className="budget-grid">
        {budgets.length === 0 && <p className="muted">No budgets yet. Set a limit above.</p>}
        {budgets.map((b) => {
          const over = b.percent > 100;
          const pct = Math.min(100, b.percent);
          return (
            <div className="card budget-card" key={b.id}>
              <div className="budget-head">
                <strong>{b.category_name}</strong>
                <button className="btn-link danger" onClick={() => remove(b.id)}>✕</button>
              </div>
              <div className="muted small">{b.period}</div>
              <div className="bar-track tall">
                <div className="bar-fill" style={{
                  width: `${pct}%`,
                  background: over ? "var(--red)" : pct > 80 ? "var(--amber)" : "var(--green)",
                }} />
              </div>
              <div className="budget-foot">
                <span className={over ? "neg" : ""}>{formatMoney(b.spent, b.currency)} spent</span>
                <span className="muted">of {formatMoney(b.amount, b.currency)}</span>
              </div>
              <div className={`small ${over ? "neg" : "muted"}`}>
                {over ? `Over by ${formatMoney(-b.remaining, b.currency)}`
                      : `${formatMoney(b.remaining, b.currency)} left`}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
