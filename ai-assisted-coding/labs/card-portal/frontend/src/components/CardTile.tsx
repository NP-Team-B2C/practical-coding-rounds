import type { Card } from "../api/types";
import { formatDate } from "../utils/dates";
import { StatusBadge } from "./StatusBadge";

interface Props {
  card: Card;
}

export function CardTile({ card }: Props) {
  return (
    <article className="card-tile" data-testid={`card-${card.id}`}>
      <header>
        <span className="card-kind">{card.kind === "virtual" ? "Virtual card" : "Physical card"}</span>
        <StatusBadge status={card.status} />
      </header>
      <p className="card-number">•••• {card.last4}</p>
      <p className="muted small">Issued {formatDate(card.created_at)}</p>
    </article>
  );
}
