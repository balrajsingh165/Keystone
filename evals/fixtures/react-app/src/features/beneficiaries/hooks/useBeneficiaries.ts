import { useEffect, useState } from "react";
import { getBeneficiaries, type Beneficiary } from "../../../shared/api/beneficiaries";

type Status = "loading" | "error" | "success";

/** Loads the customer's beneficiaries, optionally only the active ones. */
export function useBeneficiaries(activeOnly: boolean) {
  const [items, setItems] = useState<Beneficiary[]>([]);
  const [status, setStatus] = useState<Status>("loading");
  const filter = { activeOnly };

  useEffect(() => {
    let cancelled = false;
    setStatus("loading");
    getBeneficiaries(filter)
      .then((list) => {
        if (cancelled) return;
        setItems(list);
        setStatus("success");
      })
      .catch(() => !cancelled && setStatus("error"));
    return () => {
      cancelled = true;
    };
  }, [filter]);

  return { items, status };
}
