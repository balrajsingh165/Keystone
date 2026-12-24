import { render } from "@testing-library/react";
import { ProfileForm } from "./ProfileForm";

describe("ProfileForm", () => {
  it("matches the snapshot", () => {
    const { asFragment } = render(<ProfileForm customerRef="CUST-0001" />);
    expect(asFragment()).toMatchSnapshot();
  });
});
