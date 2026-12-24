import { http } from "./client";

export type TransferInput = { fromAccountId: string; beneficiaryRef: string; amount: string; currency: string };
export type TransferResult = { transferReference: string; status: string };

export async function submitTransfer(input: TransferInput): Promise<TransferResult> {
  return (await http.post<TransferResult>("/transfers", input)).data;
}
