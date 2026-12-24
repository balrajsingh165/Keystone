import { http } from "./client";

export type Beneficiary = {
  beneficiaryRef: string;
  name: string;
  maskedAccountNumber: string;
  active: boolean;
};

export type BeneficiaryFilter = { activeOnly?: boolean; search?: string };

/** GET /api/beneficiaries for the signed-in customer. */
export async function getBeneficiaries(filter: BeneficiaryFilter = {}): Promise<Beneficiary[]> {
  const { data } = await http.get<Beneficiary[]>("/beneficiaries", { params: filter });
  return data;
}
