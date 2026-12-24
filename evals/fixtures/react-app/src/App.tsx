import { useState } from "react";
import { AccountPage } from "./features/accounts/components/AccountPage";
import { BeneficiaryList } from "./features/beneficiaries/components/BeneficiaryList";
import { DashboardScreen } from "./features/dashboard/components/DashboardScreen";
import { PaymentsPage } from "./features/payments/components/PaymentsPage";
import { ProfileForm } from "./features/profile/components/ProfileForm";
import { StatementsScreen } from "./features/statements/components/StatementsScreen";

const screens = ["dashboard", "account", "statements", "payments", "beneficiaries", "profile"] as const;
type Screen = (typeof screens)[number];

export function App() {
  const [screen, setScreen] = useState<Screen>("dashboard");
  return (
    <>
      <nav aria-label="Main">
        {screens.map((s) => (
          <button key={s} type="button" aria-current={s === screen ? "page" : undefined} onClick={() => setScreen(s)}>
            {s}
          </button>
        ))}
      </nav>
      {screen === "dashboard" && <DashboardScreen />}
      {screen === "account" && <AccountPage />}
      {screen === "statements" && <StatementsScreen accountId="ACC-0001" />}
      {screen === "payments" && <PaymentsPage />}
      {screen === "beneficiaries" && <BeneficiaryList />}
      {screen === "profile" && <ProfileForm customerRef="CUST-0001" />}
    </>
  );
}
