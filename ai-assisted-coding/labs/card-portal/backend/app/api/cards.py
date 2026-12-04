from typing import List

from fastapi import APIRouter

from app.api.deps import SessionDep
from app.repositories import accounts as accounts_repo
from app.repositories import cards as cards_repo
from app.schemas import CardOut
from app.services import cards as cards_service

router = APIRouter(tags=["cards"])


@router.get("/accounts/{account_id}/cards", response_model=List[CardOut])
def list_cards(account_id: int, session: SessionDep):
    accounts_repo.get_account(session, account_id)
    return cards_repo.list_cards(session, account_id)


@router.post("/cards/{card_id}/freeze", response_model=CardOut)
def freeze(card_id: int, session: SessionDep):
    return cards_service.freeze_card(session, card_id)


@router.post("/cards/{card_id}/unfreeze", response_model=CardOut)
def unfreeze(card_id: int, session: SessionDep):
    return cards_service.unfreeze_card(session, card_id)


@router.post("/cards/{card_id}/replace", response_model=CardOut, status_code=201)
def replace(card_id: int, session: SessionDep):
    return cards_service.replace_card(session, card_id)
