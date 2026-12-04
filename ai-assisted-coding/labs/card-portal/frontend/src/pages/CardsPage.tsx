import { listCards } from "../api/client";
import { CardTile } from "../components/CardTile";
import { useAsync } from "../hooks/useAsync";

export function CardsPage({ accountId }: { accountId: number }) {
  const cards = useAsync(() => listCards(accountId), [accountId]);

  return (
    <div>
      <h2>Cards</h2>
      {cards.error && <p role="alert" className="error">{cards.error}</p>}
      {cards.loading && <p className="muted">Loading…</p>}
      <div className="card-grid">
        {cards.data?.map((card) => (
          <CardTile key={card.id} card={card} />
        ))}
      </div>
    </div>
  );
}
