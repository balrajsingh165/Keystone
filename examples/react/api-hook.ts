// Demonstrates: REACT-003, CORE-023
// File: src/features/address/api/useUpdateAddress.ts
/** @file Address reads and writes, made only through the shared API layer with a timeout on each call. */
import { apiClient, useMutation, useQuery, useQueryClient } from "@/shared/api";
import type { AddressInput, AddressResponse } from "../types";

const REQUEST_TIMEOUT_MS = 5_000;
const MAX_READ_RETRIES = 2;

/** One place for the address query keys so reads and writes stay in step. */
export const addressKeys = Object.freeze({
  detail: (customerRef: string) => ["address", customerRef] as const,
});

/** Builds the address path, encoding the reference so it can never change the route. */
function addressPath(customerRef: string): string {
  return `/api/v1/customers/${encodeURIComponent(customerRef)}/address`;
}

/** Loads the current address through the shared API layer, with a timeout and bounded retries. */
export function useAddress(customerRef: string) {
  return useQuery({
    queryKey: addressKeys.detail(customerRef),
    queryFn: ({ signal }) =>
      apiClient.get<AddressResponse>(addressPath(customerRef), {
        timeoutMs: REQUEST_TIMEOUT_MS,
        signal,
      }),
    retry: MAX_READ_RETRIES,
  });
}

/** Saves an address change; writes are never retried automatically, so a save cannot run twice. */
export function useUpdateAddress(customerRef: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (input: AddressInput) =>
      apiClient.put<AddressResponse>(addressPath(customerRef), input, {
        timeoutMs: REQUEST_TIMEOUT_MS,
      }),
    retry: 0,
    onSuccess: (saved) => {
      queryClient.setQueryData(addressKeys.detail(customerRef), saved);
    },
  });
}
