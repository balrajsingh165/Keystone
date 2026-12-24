import { useState } from "react";
import { submitTransfer, type TransferInput, type TransferResult } from "../../../shared/api/transfers";

type State =
  | { status: "idle" }
  | { status: "submitting" }
  | { status: "done"; result: TransferResult }
  | { status: "error" };

/** Wraps the shared transfers API with request state for the transfer form. */
export function useSubmitTransfer() {
  const [state, setState] = useState<State>({ status: "idle" });

  async function submit(input: TransferInput) {
    setState({ status: "submitting" });
    try {
      setState({ status: "done", result: await submitTransfer(input) });
    } catch {
      setState({ status: "error" });
    }
  }

  return { state, submit, reset: () => setState({ status: "idle" }) };
}
