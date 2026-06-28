import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { Account, Category, Transaction } from "../types";
import { formatDate, formatMoney } from "../util";

const blankForm = {
  account_id: "",
  type: "debit" as "debit" | "credit",
  amount: "",
  date: new Date().toISOString().slice(0, 10),
  description: "",
  category_id: "",
};

export function Transactions() {
  const [txns, setTxns] = useState<Transaction[]>([]);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [filterAccount, setFilterAccount] = useState("");
  const [search, setSearch] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(blankForm);
  const [error, setError] = useState("");

  const catName = (id: string | null) =>
    categories.find((c) => c.id === id)?.name ?? "Uncategorized";

  const load = async () => {
    const params: Record<string, string> = {};
    if (filterAccount) params.account_id = filterAccount;
    if (search) params.search = search;
    const list = await api.listTransactions(params);
    setTxns(list.items);
  };

  useEffect(() => {
    Promise.all([api.listAccounts(), api.listCategories()]).then(([a, c]) => {
      setAccounts(a);
      setCategories(c);
      if (a[0]) setForm((f) => ({ ...f, account_id: a[0].id }));
    });
  }, []);

  useEffect(() => { load(); /* eslint-disable-next-line */ }, [filterAccount]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await api.createTransaction({
        account_id: form.account_id,
        type: form.type,
        amount: parseFloat(form.amount),
        date: form.date,
        description: form.description,
        category_id: form.category_id || null,
      });
      setForm({ ...blankForm, account_id: form.account_id });
      setShowForm(false);
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add");
    }
  };

  const recategorize = async (t: Transaction, categoryId: string) => {
    await api.updateTransaction(t.id, { category_id: categoryId || null });
    load();
  };

  const remove = async (t: Transaction) => {
    if (!confirm("Delete this transaction?")) return;
    await api.deleteTransaction(t.id);
    load();
  };

  return (
    <div>
      <header className="page-head">
        <h1>Transactions</h1>
        <button className="btn primary" onClick={() => setShowForm((s) => !s)}>
          {showForm ? "Close" : "+ Add transaction"}
        </button>
      </header>

      {error && <div className="alert error">{error}</div>}

      {showForm && (
        <form className="card inline-form" onSubmit={submit}>
          <select value={form.account_id}
            onChange={(e) => setForm({ ...form, account_id: e.target.value })} required>
            {accounts.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
          </select>
          <select value={form.type}
            onChange={(e) => setForm({ ...form, type: e.target.value as "debit" | "credit" })}>
            <option value="debit">Expense</option>
            <option value="credit">Income</option>
          </select>
          <input type="number" step="0.01" min="0" placeholder="Amount" value={form.amount}
            onChange={(e) => setForm({ ...form, amount: e.target.value })} required />
          <input type="date" value={form.date}
            onChange={(e) => setForm({ ...form, date: e.target.value })} required />
          <input placeholder="Description" value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })} required />
          <select value={form.category_id}
            onChange={(e) => setForm({ ...form, category_id: e.target.value })}>
            <option value="">Auto-categorize</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <button className="btn primary">Save</button>
        </form>
      )}

      <div className="toolbar">
        <select value={filterAccount} onChange={(e) => setFilterAccount(e.target.value)}>
          <option value="">All accounts</option>
          {accounts.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
        </select>
        <input placeholder="Search description…" value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && load()} />
        <button className="btn" onClick={load}>Search</button>
      </div>

      <div className="card no-pad">
        <table className="table">
          <thead>
            <tr><th>Date</th><th>Description</th><th>Category</th><th className="right">Amount</th><th></th></tr>
          </thead>
          <tbody>
            {txns.length === 0 && (
              <tr><td colSpan={5} className="muted center pad">No transactions yet.</td></tr>
            )}
            {txns.map((t) => (
              <tr key={t.id}>
                <td className="nowrap">{formatDate(t.date)}</td>
                <td>{t.description}</td>
                <td>
                  <select className="cat-select" value={t.category_id ?? ""}
                    onChange={(e) => recategorize(t, e.target.value)}
                    title={catName(t.category_id)}>
                    <option value="">Uncategorized</option>
                    {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                  </select>
                </td>
                <td className={`right nowrap ${t.type === "credit" ? "pos" : "neg"}`}>
                  {t.type === "credit" ? "+" : "−"}{formatMoney(t.amount, t.currency)}
                </td>
                <td><button className="btn-link danger" onClick={() => remove(t)}>✕</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
