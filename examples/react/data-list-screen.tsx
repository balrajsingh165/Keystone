// Demonstrates: REACT-004, REACT-009
// File: src/features/payments/components/RecentPayments.tsx
/** @file Recent payments screen: one bounded page from the shared query layer, four render states. */
import { Alert, Button, EmptyState, Spinner, Table } from "@example/design-system";
import { formatAmount, formatDate } from "@/shared/format";
import { useRecentPayments } from "../api/useRecentPayments";

type Props = { customerRef: string };

/**
 * Shows a customer's recent payments so they can confirm a transfer went through.
 * Server data stays in the shared query cache and is never copied into global state;
 * a retry's outcome lands in that cache, which this screen already renders.
 */
export function RecentPayments({ customerRef }: Props) {
  const { data, isPending, isError, refetch } = useRecentPayments(customerRef);

  if (isPending) {
    return <Spinner label="Loading recent payments" />;
  }

  if (isError) {
    return (
      <Alert tone="error">
        We could not load your payments.
        <Button variant="secondary" onClick={() => void refetch()}>
          Try again
        </Button>
      </Alert>
    );
  }

  if (data.length === 0) {
    return <EmptyState title="No payments yet" description="Payments you make will appear here." />;
  }

  return (
    <Table caption="Recent payments">
      <Table.Head>
        <Table.Row>
          <Table.HeaderCell>Date</Table.HeaderCell>
          <Table.HeaderCell>Paid to</Table.HeaderCell>
          <Table.HeaderCell align="end">Amount</Table.HeaderCell>
        </Table.Row>
      </Table.Head>
      <Table.Body>
        {data.map((payment) => (
          <Table.Row key={payment.paymentRef}>
            <Table.Cell>{formatDate(payment.createdAt)}</Table.Cell>
            <Table.Cell>{payment.payeeName}</Table.Cell>
            <Table.Cell align="end">{formatAmount(payment.amount, payment.currency)}</Table.Cell>
          </Table.Row>
        ))}
      </Table.Body>
    </Table>
  );
}
