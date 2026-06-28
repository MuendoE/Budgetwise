export interface User {
  id: string;
  email: string;
  full_name: string | null;
  currency: string;
  is_active: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export type AccountType =
  | "cheque" | "savings" | "credit_card" | "loan" | "investment" | "cash" | "other";

export interface Account {
  id: string;
  name: string;
  type: AccountType;
  institution: string | null;
  currency: string;
  balance: number;
  source: string;
}

export interface Category {
  id: string;
  name: string;
  parent_id: string | null;
  icon: string | null;
  color: string | null;
  is_income: boolean;
  is_system: boolean;
}

export type TxnType = "debit" | "credit";

export interface Transaction {
  id: string;
  account_id: string;
  category_id: string | null;
  amount: number;
  type: TxnType;
  currency: string;
  date: string;
  description: string;
  merchant: string | null;
  notes: string | null;
  is_transfer: boolean;
  pending: boolean;
  source: string;
}

export interface TransactionList {
  items: Transaction[];
  total: number;
  limit: number;
  offset: number;
}

export type BudgetPeriod = "weekly" | "monthly" | "yearly";

export interface BudgetProgress {
  id: string;
  category_id: string;
  name: string | null;
  amount: number;
  period: BudgetPeriod;
  currency: string;
  spent: number;
  remaining: number;
  percent: number;
  category_name: string;
}

export interface CategorySpend {
  category_id: string | null;
  category_name: string;
  total: number;
}

export interface DashboardSummary {
  net_worth: number;
  total_balance: number;
  income_this_month: number;
  expenses_this_month: number;
  net_this_month: number;
  spend_by_category: CategorySpend[];
  currency: string;
}

export interface ImportResult {
  imported: number;
  duplicates: number;
  auto_categorized: number;
  errors: string[];
}
