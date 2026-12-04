import { useState } from "react";
import { generateStatement, listStatements } from "../api/client";
import { StatementList } from "../components/StatementList";
import { useAsync } from "../hooks/useAsync";

export function StatementsPage({ accountId }: { accountId: number }) {
  const statements = useAsync(() => listStatements(accountId), [accountId]);
  const [message, setMessage] = useState<string | null>(null);

  async function generate() {
    setMessage(null);
    try {
      await generateStatement(accountId);
      statements.reload();
    } catch (err) {
      setMessage((err as Error).message);
    }
  }

  return (
    <div>
      <h2>Statements</h2>
      <button type="button" onClick={generate}>
        Generate latest statement
      </button>
      {message && <p role="alert" className="error">{message}</p>}
      {statements.data && <StatementList statements={statements.data} />}
    </div>
  );
}
