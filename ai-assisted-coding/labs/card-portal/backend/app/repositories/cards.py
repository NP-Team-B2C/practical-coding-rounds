from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import NotFound
from app.models import Card


def get_card(session: Session, card_id: int) -> Card:
    card = session.get(Card, card_id)
    if card is None:
        raise NotFound(f"card {card_id} not found")
    return card


def list_cards(session: Session, account_id: int) -> List[Card]:
    stmt = select(Card).where(Card.account_id == account_id).order_by(Card.id)
    return list(session.scalars(stmt))
