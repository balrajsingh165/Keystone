import { http } from "./client";

export type AccountListItem = {
  accountId: string;
  accountNumber: string;
  nickname: string;
  customerName: string;
};

/** Amounts arrive as decimal strings with a separate ISO currency code. */
export type Money = { amount: string; currency: string };

export type Transaction = {
  transactionRef: string;
  bookedOn: string;
  description: string;
  amount: string;
  currency: string;
};

export type StatementLine = Omit<Transaction, "transactionRef"> & { statementRef: string };

export type Alert = { alertRef: string; message: string };

export async function getAccounts(): Promise<AccountListItem[]> {
  return (await http.get<AccountListItem[]>("/accounts")).data;
}

export async function getAccountBalance(accountId: string): Promise<Money> {
  return (await http.get<Money>(`/accounts/${accountId}/balance`)).data;
}

export async function getRecentTransactions(accountId: string): Promise<Transaction[]> {
  return (await http.get<Transaction[]>(`/accounts/${accountId}/transactions`)).data;
}

/** from/to are yyyy-mm-dd (see toApiDate in src/shared/utils/date.ts); both optional. */
export async function getStatements(accountId: string, from?: string, to?: string): Promise<StatementLine[]> {
  return (await http.get<StatementLine[]>(`/accounts/${accountId}/statements`, { params: { from, to } })).data;
}

export async function getAlerts(): Promise<Alert[]> {
  return (await http.get<Alert[]>("/alerts")).data;
}
