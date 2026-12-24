import { formatAmount, formatDate, maskAccountNumber } from "./index";

describe("shared formatters", () => {
  it("formats an amount string with its currency", () => {
    expect(formatAmount("125000.5", "INR")).toContain("1,25,000.50");
  });

  it("returns an empty string for a malformed amount", () => {
    expect(formatAmount("not-a-number", "INR")).toBe("");
  });

  it("masks all but the last four characters of an account number", () => {
    expect(maskAccountNumber("ACCTNO-REDACTED-0001")).toBe("XXXX0001");
  });

  it("formats an ISO date for display", () => {
    expect(formatDate("2026-11-02")).toBe("2 Nov 2026");
  });
});
