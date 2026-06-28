import type {
  Account, AuthResponse, BudgetProgress, Category, DashboardSummary,
  ImportResult, Transaction, TransactionList,
} from "../types";

// Resolve the API base URL in priority order:
//  1. VITE_API_URL  — explicit full URL (used in local dev via frontend/.env)
//  2. VITE_API_HOST — bare host injected by Render's blueprint from the API service
//  3. "/api"        — same-origin fallback
const explicitUrl = import.meta.env.VITE_API_URL as string | undefined;
const apiHost = import.meta.env.VITE_API_HOST as string | undefined;
const BASE = explicitUrl ?? (apiHost ? `https://${apiHost}/api` : "/api");
const TOKEN_KEY = "budgetwise_token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t: string) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = tokenStore.get();
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${BASE}${path}`, { ...init, headers });
  if (res.status === 204) return undefined as T;

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = (data && (data.detail ?? data.message)) || res.statusText;
    throw new ApiError(res.status, typeof detail === "string" ? detail : "Request failed");
  }
  return data as T;
}

export const api = {
  // Auth
  register: (body: { email: string; password: string; full_name?: string }) =>
    request<AuthResponse>("/auth/register", { method: "POST", body: JSON.stringify(body) }),
  login: (email: string, password: string) => {
    const form = new URLSearchParams({ username: email, password });
    return request<AuthResponse>("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form,
    });
  },
  me: () => request<AuthResponse["user"]>("/auth/me"),

  // Accounts
  listAccounts: () => request<Account[]>("/accounts"),
  createAccount: (body: Partial<Account>) =>
    request<Account>("/accounts", { method: "POST", body: JSON.stringify(body) }),
  deleteAccount: (id: string) => request<void>(`/accounts/${id}`, { method: "DELETE" }),

  // Categories
  listCategories: () => request<Category[]>("/categories"),

  // Transactions
  listTransactions: (params: Record<string, string> = {}) => {
    const qs = new URLSearchParams(params).toString();
    return request<TransactionList>(`/transactions${qs ? `?${qs}` : ""}`);
  },
  createTransaction: (body: Record<string, unknown>) =>
    request<Transaction>("/transactions", { method: "POST", body: JSON.stringify(body) }),
  updateTransaction: (id: string, body: Record<string, unknown>) =>
    request<Transaction>(`/transactions/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteTransaction: (id: string) =>
    request<void>(`/transactions/${id}`, { method: "DELETE" }),

  // Budgets
  listBudgets: () => request<BudgetProgress[]>("/budgets"),
  createBudget: (body: Record<string, unknown>) =>
    request<BudgetProgress>("/budgets", { method: "POST", body: JSON.stringify(body) }),
  deleteBudget: (id: string) => request<void>(`/budgets/${id}`, { method: "DELETE" }),

  // Imports
  importCsv: (accountId: string, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<ImportResult>(`/imports/csv/${accountId}`, { method: "POST", body: form });
  },

  // Analytics
  summary: () => request<DashboardSummary>("/analytics/summary"),
};

export { ApiError };
