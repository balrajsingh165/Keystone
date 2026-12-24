import { render } from "@testing-library/react";
import { TransferForm } from "./TransferForm";

describe("TransferForm", () => {
  it("matches the snapshot", () => {
    const { asFragment } = render(<TransferForm fromAccountId="ACC-0001" />);
    expect(asFragment()).toMatchSnapshot();
  });
});
