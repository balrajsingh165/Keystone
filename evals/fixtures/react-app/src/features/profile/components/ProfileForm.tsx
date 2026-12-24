import { type FormEvent, useState } from "react";
import { updateProfile } from "../../../shared/api/customers";

type Props = { customerRef: string };

/** Lets the customer change their display name and language. */
export function ProfileForm({ customerRef }: Props) {
  const [displayName, setDisplayName] = useState("");
  const [language, setLanguage] = useState("en");
  const [saved, setSaved] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = { displayName, language };
    console.log("submitting profile", values);
    await updateProfile(customerRef, values);
    setSaved(true);
  }

  return (
    <form onSubmit={handleSubmit}>
      <input placeholder="Display name" value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
      <select value={language} onChange={(e) => setLanguage(e.target.value)}>
        <option value="en">English</option>
        <option value="hi">Hindi</option>
      </select>
      {saved && <p>Saved</p>}
      <button type="submit">Save</button>
    </form>
  );
}
