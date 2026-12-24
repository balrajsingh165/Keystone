// Demonstrates: NODE-002, NODE-009, CORE-025
// File: src/address/address.schema.ts
/** @file Boundary schemas for address changes, shared by the route and the service types. */
import { z } from "@/shared/schema";

/** Path parameters; customerRef is an internal reference, never a customer identifier. */
export const addressParamsSchema = z.object({ customerRef: z.string().regex(/^[A-Z0-9-]{4,32}$/) });

/** The address body as typed by the customer, with every field length-limited and no extras. */
export const updateAddressSchema = z
  .object({
    line1: z.string().trim().min(1).max(120),
    line2: z.string().trim().max(120).optional(),
    city: z.string().trim().min(1).max(60),
    pinCode: z.string().regex(/^\d{6}$/),
  })
  .strict();

/** A validated address change; inferred from the schema so the type and the rules never drift. */
export type UpdateAddressInput = z.infer<typeof updateAddressSchema>;

// File: src/address/address.routes.ts
/** @file HTTP routes for address changes: validate at the boundary, then delegate to the service. */
import { Router } from "express";
import { addressParamsSchema, updateAddressSchema } from "./address.schema";
import type { AddressService } from "./address.service";

/** Builds the address router; the handler validates and delegates and holds no business logic. */
export function addressRouter(service: AddressService): Router {
  const router = Router();
  router.put("/api/v1/customers/:customerRef/address", async (request, response) => {
    const { customerRef } = addressParamsSchema.parse(request.params);
    const input = updateAddressSchema.parse(request.body);
    response.status(200).json(await service.updateAddress(customerRef, input));
  });
  return router;
}

// File: src/address/address.service.ts
/** @file Address rules: the only layer that decides what an address change means. */
import { NotFoundError } from "@/shared/errors";
import { logger } from "@/shared/logger";
import type { AddressRepository } from "./address.repository";
import type { UpdateAddressInput } from "./address.schema";

/** What callers get back: the fields the screen shows, never the database row. */
export type AddressView = { customerRef: string; city: string; pinCode: string };

/** Applies address changes so route handlers stay thin and the database row never leaves here. */
export class AddressService {
  /** Receives the repository so tests can pass an in-memory fake. */
  constructor(private readonly repository: AddressRepository) {}

  /** Saves the change and logs only the internal reference, never the address itself. */
  async updateAddress(customerRef: string, input: UpdateAddressInput): Promise<AddressView> {
    const saved = await this.repository.updateAddress(customerRef, input);
    if (saved === undefined) {
      throw new NotFoundError("customer", customerRef);
    }
    logger.info("address updated", { customerRef });
    return { customerRef, city: saved.city, pinCode: saved.pinCode };
  }
}
