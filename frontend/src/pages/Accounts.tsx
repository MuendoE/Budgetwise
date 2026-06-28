import { useEffect, useRef, useState } from "react";
import { api } from "../api/client";
import type { Account, AccountType, ImportResult } from "../types";
import { formatMoney } from "../util";

const TYPES: AccountType[] = ["cheque", "savings", "credit_card", "loan", "investment", "cash", "other"];

export function Accounts() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [name, setName] = useState("");
  const [type, setType] = useState<AccountType>("cheque");
  const [balance, setBalance] = useState("");
  const [error, setError] = useState("");
  const [importMsg, setImportMsg] = useState<{ id: string; result: ImportResult } | null>(null);
  const fileInputs = useRef<Record<string, HTMLInputElement | null>>({});

  const load = () => api.listAccounts().then(setAccounts);
  useEffect(() => { load(); }, []);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await api.createAccount({
        name,
        type,
        balance: parseFloat(balance || "0"),
      });
      setName(""); setBalance("");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create account");
    }
  };

  const remove = async (id: string) => {
    if (!confirm("Delete this account and all its transactions?")) return;
    await api.deleteAccount(id);
    load();
  };

  const onFile = async (accountId: string, file: File) => {
    setError(""); setImportMsg(null);
    try {
      const result = await api.importCsv(accountId, file);
      setImportMsg({ id: accountId, result });
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Import failed");
    }
  };

  return (
    <div>
      <header className="page-head"><h1>Accounts</h1></header>
      {error && <div className="alert error">{error}</div>}

      <form className="card inline-form" onSubmit={submit}>
        <input placeholder="Account name (e.g. FNB Cheque)" value={name}
          onChange={(e) => setName(e.target.value)} required />
        <select value={type} onChange={(e) => setType(e.target.value as AccountType)}>
          {TYPES.map((t) => <option key={t} value={t}>{t.replace("_", " ")}</option>)}
        </select>
        <input type="number" step="0.01" placeholder="Opening balance" value={balance}
          onChange={(e) => setBalance(e.target.value)} />
        <button className="btn primary">Add account</button>
      </form>

      <div className="account-grid">
        {accounts.length === 0 && <p className="muted">No accounts yet. Add one above.</p>}
        {accounts.map((a) => (
          <div className="card account-card" key={a.id}>
            <div className="account-head">
              <div>
                <strong>{a.name}</strong>
                <div className="muted small">{a.type.replace("_", " ")} · {a.source}</div>
              </div>
              <button className="btn-link danger" onClick={() => remove(a.id)}>✕</button>
            </div>
            <div className="account-balance">{formatMoney(a.balance, a.currency)}</div>

            <input type="file" accept=".csv" hidden
              ref={(el) => { fileInputs.current[a.id] = el; }}
              onChange={(e) => e.target.files?.[0] && onFile(a.id, e.target.files[0])} />
            <button className="btn" onClick={() => fileInputs.current[a.id]?.click()}>
              Import CSV statement
            </button>

            {importMsg?.id === a.id && (
              <div className="alert ok small">
                Imported {importMsg.result.imported} · {importMsg.result.auto_categorized} auto-categorized
                {importMsg.result.duplicates > 0 && ` · ${importMsg.result.duplicates} duplicates skipped`}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
