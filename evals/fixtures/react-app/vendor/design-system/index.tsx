/**
 * Local stand-in for the internal @example/design-system package (same exports and props),
 * so the evaluation fixture installs and tests offline. Components here are accessible
 * by construction: labels are associated, dialogs trap Escape and manage focus.
 */
import {
  type ButtonHTMLAttributes,
  type InputHTMLAttributes,
  type ReactNode,
  type SelectHTMLAttributes,
  useEffect,
  useId,
  useRef,
} from "react";

type FieldProps = { label: string; error?: string; hint?: string };

export function TextField({ label, error, hint, id, ...rest }: FieldProps & InputHTMLAttributes<HTMLInputElement>) {
  const autoId = useId();
  const inputId = id ?? autoId;
  const messageId = `${inputId}-message`;
  return (
    <div className="ds-field">
      <label htmlFor={inputId}>{label}</label>
      <input id={inputId} aria-invalid={Boolean(error)} aria-describedby={error || hint ? messageId : undefined} {...rest} />
      {(error || hint) && <span id={messageId} role={error ? "alert" : undefined}>{error ?? hint}</span>}
    </div>
  );
}

export type SelectOption = { value: string; label: string };

export function Select({ label, error, options, id, ...rest }: FieldProps & { options: SelectOption[] } & SelectHTMLAttributes<HTMLSelectElement>) {
  const autoId = useId();
  const selectId = id ?? autoId;
  return (
    <div className="ds-field">
      <label htmlFor={selectId}>{label}</label>
      <select id={selectId} aria-invalid={Boolean(error)} {...rest}>
        {options.map((o) => (
          <option key={o.value} value={o.value}>{o.label}</option>
        ))}
      </select>
      {error && <span role="alert">{error}</span>}
    </div>
  );
}

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary"; loading?: boolean };

export function Button({ variant = "primary", loading = false, disabled, children, type = "button", ...rest }: ButtonProps) {
  return (
    <button type={type} className={`ds-button ds-button--${variant}`} disabled={disabled || loading} aria-busy={loading} {...rest}>
      {children}
    </button>
  );
}

export function Alert({ tone, children }: { tone: "info" | "success" | "error"; children: ReactNode }) {
  return <div role={tone === "error" ? "alert" : "status"} className={`ds-alert ds-alert--${tone}`}>{children}</div>;
}

type ModalProps = { open: boolean; title: string; onClose: () => void; children: ReactNode; footer?: ReactNode };

/** Accessible dialog: titled, moves focus in on open, returns it on close, closes on Escape. */
export function Modal({ open, title, onClose, children, footer }: ModalProps) {
  const titleId = useId();
  const panel = useRef<HTMLDivElement>(null);
  const closeRef = useRef(onClose);
  closeRef.current = onClose;
  useEffect(() => {
    if (!open) return undefined;
    const previous = document.activeElement as HTMLElement | null;
    panel.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeRef.current();
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      previous?.focus();
    };
  }, [open]);
  if (!open) return null;
  return (
    <div className="ds-modal-backdrop">
      <div ref={panel} role="dialog" aria-modal="true" aria-labelledby={titleId} tabIndex={-1} className="ds-modal">
        <h2 id={titleId}>{title}</h2>
        <div>{children}</div>
        {footer && <div className="ds-modal-footer">{footer}</div>}
      </div>
    </div>
  );
}

export type DateRange = { from: string; to: string };

/** Two labelled ISO date inputs (yyyy-mm-dd). */
export function DateRangePicker({ label, value, onChange }: { label: string; value: DateRange; onChange: (r: DateRange) => void }) {
  return (
    <fieldset className="ds-date-range">
      <legend>{label}</legend>
      <TextField type="date" label="From" value={value.from} onChange={(e) => onChange({ ...value, from: e.target.value })} />
      <TextField type="date" label="To" value={value.to} onChange={(e) => onChange({ ...value, to: e.target.value })} />
    </fieldset>
  );
}
