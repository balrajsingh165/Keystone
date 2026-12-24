import { http } from "./client";

export type AddressUpdate = { line1: string; line2?: string; city: string; pinCode: string };
export type ProfileUpdate = { displayName: string; language: string };

/** The update-address API: PUT /api/customers/{customerRef}/address. */
export async function updateAddress(customerRef: string, address: AddressUpdate): Promise<void> {
  await http.put(`/customers/${customerRef}/address`, address);
}

export async function updateProfile(customerRef: string, profile: ProfileUpdate): Promise<void> {
  await http.put(`/customers/${customerRef}/profile`, profile);
}
