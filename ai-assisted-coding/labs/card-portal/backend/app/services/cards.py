"""Card controls: freeze, unfreeze and replace."""
from sqlalchemy.orm import Session

from app import clock
from app.errors import Conflict
from app.models import Card
from app.repositories import cards as cards_repo


def freeze_card(session: Session, card_id: int) -> Card:
    card = _open_card(session, card_id)
    card.status = "frozen"
    session.commit()
    return card


def unfreeze_card(session: Session, card_id: int) -> Card:
    card = _open_card(session, card_id)
    card.status = "active"
    session.commit()
    return card


def replace_card(session: Session, card_id: int) -> Card:
    """Close a lost or damaged card and issue a new one on the same account."""
    old = _open_card(session, card_id)
    old.status = "closed"
    new = Card(
        account_id=old.account_id,
        last4=_next_last4(old.last4),
        kind=old.kind,
        status="active",
        created_at=clock.now(),
    )
    session.add(new)
    session.commit()
    return new


def _open_card(session: Session, card_id: int) -> Card:
    card = cards_repo.get_card(session, card_id)
    if card.status == "closed":
        raise Conflict(f"card {card_id} is closed", code="card_closed")
    return card


def _next_last4(last4: str) -> str:
    # Real cards get random numbers from the issuer; a fixed step keeps demos and tests predictable.
    return str((int(last4) + 1111) % 10_000).zfill(4)
