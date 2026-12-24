// Demonstrates: REACT-011, CORE-007
// File: src/features/address/components/AddressForm.test.tsx
/** @file Proves the address form by what a customer does and sees, with the API hook replaced. */
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, type Mock, vi } from "vitest";
import { useUpdateAddress } from "../api/useUpdateAddress";
import { AddressForm } from "./AddressForm";

vi.mock("../api/useUpdateAddress");

type MutationState = ReturnType<typeof useUpdateAddress>;
type User = ReturnType<typeof userEvent.setup>;

/** Stubs the hook for one test and returns a fresh mutate spy, so no state leaks between tests. */
function mockMutation(overrides: Partial<MutationState> = {}): Mock {
  const mutate = vi.fn();
  const state = { mutate, isPending: false, isError: false, isSuccess: false, ...overrides };
  vi.mocked(useUpdateAddress).mockReturnValue(state as unknown as MutationState);
  return mutate;
}

/** Fills the required fields the way a customer would, then presses save. */
async function submitAddress(user: User, pinCode: string): Promise<void> {
  await user.type(screen.getByLabelText(/address line 1/i), "Flat 1, Test Lane");
  await user.type(screen.getByLabelText(/city/i), "Testville");
  await user.type(screen.getByLabelText(/pin code/i), pinCode);
  await user.click(screen.getByRole("button", { name: /save address/i }));
}

describe("AddressForm", () => {
  it("saves the address when every required field is valid", async () => {
    const mutate = mockMutation();
    const user = userEvent.setup();
    render(<AddressForm customerRef="CUST-TEST-0001" />);
    await submitAddress(user, "999999");

    expect(mutate).toHaveBeenCalledWith(
      expect.objectContaining({ line1: "Flat 1, Test Lane", city: "Testville", pinCode: "999999" }),
    );
  });

  it("does not save and marks the field when the PIN code is malformed", async () => {
    const mutate = mockMutation();
    const user = userEvent.setup();
    render(<AddressForm customerRef="CUST-TEST-0001" />);
    await submitAddress(user, "12AB");

    expect(mutate).not.toHaveBeenCalled();
    expect(screen.getByLabelText(/pin code/i)).toHaveAttribute("aria-invalid", "true");
  });

  it("tells the customer when the save fails", () => {
    mockMutation({ isError: true });
    render(<AddressForm customerRef="CUST-TEST-0001" />);

    expect(screen.getByRole("alert")).toHaveTextContent(/could not save your address/i);
  });
});
