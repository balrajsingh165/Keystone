// Demonstrates: REACT-002, REACT-003, REACT-008, REACT-010
// File: src/features/address/components/AddressForm.tsx
/** @file Address form screen: design-system controls, shared schema validation, shared API hook. */
import { type FormEvent, useState } from "react";
import { Alert, Button, TextField } from "@example/design-system";
import { useUpdateAddress } from "../api/useUpdateAddress";
import { addressSchema, toFieldErrors, type FieldErrors } from "../types";

type Props = { customerRef: string };

/** Lets a customer correct their postal address without visiting a branch. */
export function AddressForm({ customerRef }: Props) {
  const { mutate, isPending, isError, isSuccess } = useUpdateAddress(customerRef);
  const [errors, setErrors] = useState<FieldErrors>({});

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    const parsed = addressSchema.safeParse(values);
    if (!parsed.success) {
      setErrors(toFieldErrors(parsed.error));
      return;
    }
    setErrors({});
    mutate(parsed.data);
  }

  return (
    <form onSubmit={handleSubmit} noValidate>
      <TextField name="line1" label="Address line 1" error={errors.line1} required />
      <TextField name="line2" label="Address line 2" error={errors.line2} />
      <TextField name="city" label="City" error={errors.city} required />
      <TextField name="pinCode" label="PIN code" error={errors.pinCode} inputMode="numeric" required />
      {isError && <Alert tone="error">We could not save your address. Please try again.</Alert>}
      {isSuccess && <Alert tone="success">Your address has been updated.</Alert>}
      <Button type="submit" loading={isPending}>Save address</Button>
    </form>
  );
}
