import { useState } from "react";
import { currentAccountId } from "./config";
import { CardsPage } from "./pages/CardsPage";
import { Dashboard } from "./pages/Dashboard";
import { PaymentsPage } from "./pages/PaymentsPage";
import { StatementsPage } from "./pages/StatementsPage";
import { TransactionsPage } from "./pages/TransactionsPage";

const PAGES = {
  overview: { label: "Overview", Component: Dashboard },
  transactions: { label: "Transactions", Component: TransactionsPage },
  cards: { label: "Cards", Component: CardsPage },
  statements: { label: "Statements", Component: StatementsPage },
  payments: { label: "Payments", Component: PaymentsPage },
} as const;

type PageKey = keyof typeof PAGES;

export function App() {
  const [page, setPage] = useState<PageKey>("overview");
  const accountId = currentAccountId();
  const { Component } = PAGES[page];

  return (
    <div className="app">
      <header className="topbar">
        <h1>Lakeside Card Portal</h1>
        <nav>
          {(Object.keys(PAGES) as PageKey[]).map((key) => (
            <button
              key={key}
              type="button"
              className={key === page ? "tab active" : "tab"}
              onClick={() => setPage(key)}
            >
              {PAGES[key].label}
            </button>
          ))}
        </nav>
      </header>
      <main>
        <Component accountId={accountId} />
      </main>
    </div>
  );
}
