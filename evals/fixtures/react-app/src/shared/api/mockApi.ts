import type { AxiosAdapter, AxiosResponse, InternalAxiosRequestConfig } from "axios";

/** Synthetic data only. Every response is populated and returned instantly. */
const data: Record<string, unknown> = {
  "GET /accounts": [
    { accountId: "ACC-0001", accountNumber: "ACCTNO-REDACTED-0001", nickname: "Salary", customerName: "Test Customer One" },
    { accountId: "ACC-0002", accountNumber: "ACCTNO-REDACTED-0002", nickname: "Savings", customerName: "Test Customer One" },
  ],
  "GET /accounts/ACC-0001/balance": { amount: "125000.50", currency: "INR" },
  "GET /accounts/ACC-0001/transactions": [
    { transactionRef: "TXN-0001", bookedOn: "2026-11-02", description: "Sample merchant", amount: "-1500.00", currency: "INR" },
    { transactionRef: "TXN-0002", bookedOn: "2026-11-05", description: "Salary credit", amount: "85000.00", currency: "INR" },
  ],
  "GET /accounts/ACC-0001/statements": [
    { statementRef: "STM-0001", bookedOn: "2026-10-31", description: "Opening balance", amount: "40000.00", currency: "INR" },
    { statementRef: "STM-0002", bookedOn: "2026-11-15", description: "Sample utility", amount: "-2300.00", currency: "INR" },
  ],
  "GET /beneficiaries": [
    { beneficiaryRef: "BEN-0001", name: "Sample Payee One", maskedAccountNumber: "XXXXXXXX0101", active: true },
    { beneficiaryRef: "BEN-0002", name: "Sample Payee Two", maskedAccountNumber: "XXXXXXXX0102", active: false },
  ],
  "GET /alerts": [{ alertRef: "ALR-0001", message: "Your statement for November is ready." }],
  "GET /preferences/lastSelectedAccount": { key: "lastSelectedAccount", value: null },
  "PUT /preferences/lastSelectedAccount": { ok: true },
  "PUT /customers/CUST-0001/address": { ok: true },
  "PUT /customers/CUST-0001/profile": { ok: true },
  "POST /transfers": { transferReference: "TRF-0000ABCD", status: "COMPLETED" },
};

export const mockAdapter: AxiosAdapter = async (config: InternalAxiosRequestConfig) => {
  const key = `${(config.method ?? "get").toUpperCase()} ${(config.url ?? "").split("?")[0]}`;
  const found = key in data;
  const response: AxiosResponse = {
    data: found ? data[key] : { error: "NOT_FOUND" },
    status: found ? 200 : 404,
    statusText: found ? "OK" : "Not Found",
    headers: {},
    config,
  };
  return response;
};
