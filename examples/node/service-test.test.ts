// Demonstrates: NODE-010, CORE-007
// File: src/address/address.service.test.ts
/** @file Proves the address service and its boundary schema with an in-memory repository and no I/O. */
import { describe, expect, it } from "vitest";
import { NotFoundError } from "@/shared/errors";
import type { AddressRecord, AddressRepository } from "./address.repository";
import { updateAddressSchema, type UpdateAddressInput } from "./address.schema";
import { AddressService } from "./address.service";

const CUSTOMER_REF = "CUST-TEST-0001";

const VALID_INPUT: Readonly<UpdateAddressInput> = Object.freeze({
  line1: "Flat 1, Test Lane",
  city: "Testville",
  pinCode: "999999",
});

/** Answers every update with one fixed outcome, so no test touches a database. */
function fakeRepository(outcome: AddressRecord | undefined | Error): AddressRepository {
  return {
    updateAddress: () => (outcome instanceof Error ? Promise.reject(outcome) : Promise.resolve(outcome)),
  };
}

describe("AddressService.updateAddress", () => {
  it("returns the saved address view when the customer exists", async () => {
    const service = new AddressService(fakeRepository({ customerRef: CUSTOMER_REF, ...VALID_INPUT }));

    await expect(service.updateAddress(CUSTOMER_REF, VALID_INPUT)).resolves.toEqual({
      customerRef: CUSTOMER_REF,
      city: "Testville",
      pinCode: "999999",
    });
  });

  it("throws NotFoundError when the customerRef is unknown", async () => {
    const service = new AddressService(fakeRepository(undefined));

    await expect(service.updateAddress(CUSTOMER_REF, VALID_INPUT)).rejects.toBeInstanceOf(NotFoundError);
  });

  it("passes a database failure on instead of swallowing it", async () => {
    const failure = new Error("simulated connection reset");
    const service = new AddressService(fakeRepository(failure));

    await expect(service.updateAddress(CUSTOMER_REF, VALID_INPUT)).rejects.toBe(failure);
  });
});

describe("updateAddressSchema", () => {
  it("accepts a complete, well-formed address", () => {
    expect(updateAddressSchema.safeParse(VALID_INPUT).success).toBe(true);
  });

  it("rejects a malformed PIN code before the service is called", () => {
    expect(updateAddressSchema.safeParse({ ...VALID_INPUT, pinCode: "12AB" }).success).toBe(false);
  });

  it("rejects fields the schema does not know", () => {
    expect(updateAddressSchema.safeParse({ ...VALID_INPUT, note: "extra" }).success).toBe(false);
  });
});
